"""T4: a private reminder for one household, running in its own container."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from reminder import Reminder
from schedule import NOTICE, TIMEZONE, pickup_days

log = logging.getLogger("reminder")


async def run_forever(reminder: Reminder, every_seconds: int):
    while True:
        try:
            if await asyncio.to_thread(reminder.check, datetime.now(ZoneInfo(TIMEZONE))):
                log.info("Alert sent")
            elif reminder.last_error:
                log.warning(reminder.last_error)
        except Exception:
            log.exception("The check failed")
        await asyncio.sleep(every_seconds)


def create_app(reminder: Reminder, every_seconds: int | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(run_forever(reminder, every_seconds)) if every_seconds else None
        yield
        if task:
            task.cancel()

    app = FastAPI(lifespan=lifespan)

    @app.get("/", response_class=HTMLResponse)
    def status():
        days = pickup_days(reminder.zip_code)
        return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trash pickup reminder (demo)</title>
<body style="font: 16px/1.5 system-ui; max-width: 32rem; margin: 3rem auto; padding: 0 1rem">
<h1>Trash pickup reminder</h1>
<p><strong>{escape(NOTICE)}</strong></p>
<p>Zip code {escape(reminder.zip_code)}. Alerts go out the day before pickup, to your UnitySVC notifications.</p>
<p>Next trash pickup: {days["trash"]["next"]}<br>Next recycling pickup: {days["recycling"]["next"]}</p>
<p>Last alert was for: {escape(reminder.last_alerted() or "none yet")}</p>
<p>{escape(reminder.last_error or "")}</p>"""

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


def app_from_env() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    reminder = Reminder(
        zip_code=os.environ["ZIP_CODE"],
        api_key=os.environ["UNITYSVC_API_KEY"],
        gateway=os.environ.get("UNITYSVC_GATEWAY_URL", "https://api.svcpass.com"),
        state=Path(os.environ.get("STATE_FILE", "/data/state.json")),
    )
    return create_app(reminder, every_seconds=int(os.environ.get("CHECK_SECONDS", "900")))
