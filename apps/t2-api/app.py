"""T2 and T3: the API the UnitySVC gateway calls, with the seller's key."""

import hmac
import os

from fastapi import FastAPI, Header, HTTPException

from schedule import NOTICE, InvalidZip, pickup_days


def create_app(api_key: str | None) -> FastAPI:
    app = FastAPI(title="Trash pickup days API (demo)")

    def check_key(authorization: str) -> None:
        if not api_key:
            raise HTTPException(503, "The API is not configured")
        if not hmac.compare_digest(authorization.encode(), f"Bearer {api_key}".encode()):
            raise HTTPException(401, "A valid API key is required")

    def answer(zip_code: str) -> dict:
        try:
            return pickup_days(zip_code)
        except InvalidZip as exc:
            raise HTTPException(400, str(exc)) from None

    @app.get("/api/days")
    def days(zip: str | None = None, authorization: str = Header("")):
        check_key(authorization)
        if zip is None:
            return {"usage": "Add ?zip= and a five digit zip code", "notice": NOTICE}
        return answer(zip)

    @app.get("/api/days/{zip_code}")
    def days_for(zip_code: str, authorization: str = Header("")):
        check_key(authorization)
        return answer(zip_code)

    return app


def app_from_env() -> FastAPI:
    return create_app(os.environ.get("TRASH_API_KEY"))
