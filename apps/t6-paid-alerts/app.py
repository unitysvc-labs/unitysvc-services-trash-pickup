"""T6: the seller's paid alert worker, with a health page for the connectivity test."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from unitysvc import Client as CustomerClient
from unitysvc_sellers import Client as SellerClient

from alerts import Alerts
from schedule import TIMEZONE

log = logging.getLogger("alerts")


def check(alerts: Alerts, status: dict) -> None:
    """One run. ``status["ok"]`` turns false when the run, or any customer in it, failed."""
    try:
        sent, failed = alerts.run(datetime.now(ZoneInfo(TIMEZONE)))
    except Exception as exc:
        log.warning("The run failed (%s)", type(exc).__name__)
        status["ok"] = False
        return
    status["ok"] = not failed
    if sent or failed:
        log.info("Alerts sent: %d, failed: %d", sent, failed)


async def run_forever(alerts: Alerts, status: dict, every_seconds: int):
    while True:
        await asyncio.to_thread(check, alerts, status)
        await asyncio.sleep(every_seconds)


def create_app(alerts: Alerts, every_seconds: int | None = None) -> FastAPI:
    status = {"ok": True}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(run_forever(alerts, status, every_seconds)) if every_seconds else None
        yield
        if task:
            task.cancel()

    app = FastAPI(lifespan=lifespan)
    app.state.status = status

    # Says only whether the last run worked: nothing about any customer.
    @app.get("/trash-pickup-alerts-paid/health")
    def health():
        return JSONResponse(status, status_code=200 if status["ok"] else 503)

    return app


def app_from_env() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    # Both required: without SERVICE_ID the worker would reach customers of every service the seller has.
    seller = SellerClient(api_key=os.environ["UNITYSVC_SELLER_API_KEY"])
    gateway = os.environ.get("UNITYSVC_GATEWAY_URL", "https://api.svcpass.com")
    alerts = Alerts(
        seller,
        os.environ["SERVICE_ID"],
        lambda apikey: CustomerClient(api_key=apikey, api_base_url=gateway),
        Path(os.environ.get("STATE_FILE", "state.json")),
    )
    return create_app(alerts, every_seconds=int(os.environ.get("CHECK_SECONDS", "900")))
