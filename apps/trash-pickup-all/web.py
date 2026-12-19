"""The website. It answers anyone, without a key."""

import time
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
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


def website(limit_per_minute: int = 30) -> APIRouter:
    router = APIRouter()
    limit = RateLimit(limit_per_minute)

    @router.get("/trash-pickup-all")
    def page():
        return FileResponse(PAGE, media_type="text/html")

    @router.get("/trash-pickup-all/days")
    def days(request: Request, zip: str = ""):
        if not limit.allow(request.client.host if request.client else ""):
            raise HTTPException(429, "Too many lookups. Try again in a minute.")
        try:
            return pickup_days(zip)
        except InvalidZip as exc:
            raise HTTPException(400, str(exc)) from None

    return router
