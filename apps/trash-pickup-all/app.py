"""One app for all of it: the website, the API, the alerts and the support room.

``web.py`` is T1, ``api.py`` is T2, ``alerts.py`` is T5 and ``responder.py`` is T7.
Every address is under ``/trash-pickup-all``.
"""

import asyncio
import logging
import os
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from unitysvc import Client as CustomerClient
from unitysvc_sellers import Client as SellerClient

import api
from alerts import Alerts
from responder import Responder
from schedule import TIMEZONE
from web import website

log = logging.getLogger("trash-pickup-all")


@dataclass
class Worker:
    """A job repeated on the seller's server. ``run`` returns ``(done, failed)``."""

    name: str
    run: Callable[[], tuple[int, int]]
    every_seconds: int


def check(worker: Worker, status: dict) -> None:
    """One run. The worker's status turns false when the run, or any customer in it, failed."""
    try:
        done, failed = worker.run()
    except Exception as exc:
        log.warning("%s: the run failed (%s)", worker.name, type(exc).__name__)
        status[worker.name] = False
        return
    status[worker.name] = not failed
    if done or failed:
        log.info("%s: done %d, failed %d", worker.name, done, failed)


async def run_forever(worker: Worker, status: dict):
    while True:
        await asyncio.to_thread(check, worker, status)
        await asyncio.sleep(worker.every_seconds)


def create_app(api_key: str | None, workers: list[Worker] = [], web_limit: int = 30) -> FastAPI:
    status = {worker.name: True for worker in workers}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        tasks = [asyncio.create_task(run_forever(worker, status)) for worker in workers]
        yield
        for task in tasks:
            task.cancel()

    app = FastAPI(title="Trash pickup days (demo)", lifespan=lifespan)
    app.state.status = status
    app.include_router(website(web_limit))
    app.include_router(api.create_app(api_key).router, prefix="/trash-pickup-all")

    # Says only whether each worker's last run worked: nothing about any customer.
    @app.get("/trash-pickup-all/health")
    def health():
        ok = all(status.values())
        return JSONResponse({"ok": ok, **status}, status_code=200 if ok else 503)

    return app


def app_from_env() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    seller_key = os.environ["UNITYSVC_SELLER_API_KEY"]
    # Required: without SERVICE_ID the workers would reach customers of every service the seller has.
    service_id = os.environ["SERVICE_ID"]
    gateway = os.environ.get("UNITYSVC_GATEWAY_URL", "https://api.svcpass.com")
    state = Path(os.environ.get("STATE_DIR", "state"))

    def customer(apikey: str) -> CustomerClient:
        return CustomerClient(api_key=apikey, api_base_url=gateway)

    # Each worker runs in its own thread, so each gets its own seller client.
    alerts = Alerts(SellerClient(api_key=seller_key), service_id, customer, state / "alerts.json")
    responder = Responder(SellerClient(api_key=seller_key), service_id, customer, state / "help.json")
    return create_app(
        os.environ.get("TRASH_API_KEY"),
        [
            Worker(
                "alerts",
                lambda: alerts.run(datetime.now(ZoneInfo(TIMEZONE))),
                int(os.environ.get("ALERT_SECONDS", "900")),
            ),
            Worker("help", responder.run, int(os.environ.get("ROOM_SECONDS", "10"))),
        ],
        int(os.environ.get("TRASH_WEB_LIMIT", "30")),
    )
