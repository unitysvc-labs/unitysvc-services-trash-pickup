"""T2 and T3: the API the UnitySVC gateway calls, with the seller's key."""

import hmac
import os

from fastapi import FastAPI, Header, HTTPException

from schedule import InvalidZip, pickup_days


def create_app(api_key: str | None) -> FastAPI:
    app = FastAPI(title="Trash pickup days API (demo)")

    @app.get("/api/days")
    def days(zip: str = "", authorization: str = Header("")):
        if not api_key:
            raise HTTPException(503, "The API is not configured")
        if not hmac.compare_digest(authorization.encode(), f"Bearer {api_key}".encode()):
            raise HTTPException(401, "A valid API key is required")
        try:
            return pickup_days(zip)
        except InvalidZip as exc:
            raise HTTPException(400, str(exc)) from None

    return app


def app_from_env() -> FastAPI:
    return create_app(os.environ.get("TRASH_API_KEY"))
