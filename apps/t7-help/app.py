"""T7: the seller's chat responder, with a health page for the connectivity test."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from unitysvc import Client as CustomerClient
from unitysvc_sellers import Client as SellerClient

from responder import Responder

log = logging.getLogger("help")


def check(responder: Responder, status: dict) -> None:
    """One run. ``status["ok"]`` turns false when the run, or any customer in it, failed."""
    try:
        answered, failed = responder.run()
    except Exception as exc:
        log.warning("The run failed (%s)", type(exc).__name__)
        status["ok"] = False
        return
    status["ok"] = not failed
    if answered or failed:
        log.info("Answered: %d, failed: %d", answered, failed)


async def run_forever(responder: Responder, status: dict, every_seconds: int):
    while True:
        await asyncio.to_thread(check, responder, status)
        await asyncio.sleep(every_seconds)


def create_app(responder: Responder, every_seconds: int | None = None) -> FastAPI:
    status = {"ok": True}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(run_forever(responder, status, every_seconds)) if every_seconds else None
        yield
        if task:
            task.cancel()

    app = FastAPI(lifespan=lifespan)
    app.state.status = status

    # Says only whether the last run worked: nothing about any customer.
    @app.get("/trash-pickup-help/health")
    def health():
        return JSONResponse(status, status_code=200 if status["ok"] else 503)

    return app


def app_from_env() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    # Both required: without SERVICE_ID the responder would reach customers of every service the seller has.
    seller = SellerClient(api_key=os.environ["UNITYSVC_SELLER_API_KEY"])
    gateway = os.environ.get("UNITYSVC_GATEWAY_URL", "https://api.svcpass.com")
    responder = Responder(
        seller,
        os.environ["SERVICE_ID"],
        lambda apikey: CustomerClient(api_key=apikey, api_base_url=gateway),
        Path(os.environ.get("STATE_FILE", "state.json")),
    )
    return create_app(responder, every_seconds=int(os.environ.get("CHECK_SECONDS", "10")))
