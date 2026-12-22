"""T1: a public website. UnitySVC only lists it; nothing here calls UnitySVC."""

import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse

from schedule import InvalidZip, pickup_days

PAGE = Path(__file__).parent / "index.html"
WINDOW_SECONDS = 60


class RateLimit:
    """At most ``limit`` calls per client per minute, kept in this process."""

    def __init__(self, limit: int):
        self.limit = limit
        self.window = 0
        self.seen: dict[str, int] = {}

    def allow(self, client: str) -> bool:
        window = int(time.monotonic() // WINDOW_SECONDS)
        if window != self.window:
            self.window, self.seen = window, {}
        self.seen[client] = self.seen.get(client, 0) + 1
        return self.seen[client] <= self.limit


def create_app(limit_per_minute: int = 30) -> FastAPI:
    app = FastAPI(title="Trash pickup days (demo)")
    limit = RateLimit(limit_per_minute)

    @app.get("/trash-pickup-days")
    def page():
        return FileResponse(PAGE, media_type="text/html")

    @app.get("/trash-pickup-days/days")
    def days(request: Request, zip: str = ""):
        if not limit.allow(request.client.host if request.client else ""):
            raise HTTPException(429, "Too many lookups. Try again in a minute.")
        try:
            return pickup_days(zip)
        except InvalidZip as exc:
            raise HTTPException(400, str(exc)) from None

    return app


def app_from_env() -> FastAPI:
    return create_app(int(os.environ.get("TRASH_WEB_LIMIT", "30")))
