"""Send one alert, through UnitySVC ``notify``, the day before each pickup."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import httpx

from schedule import NOTICE, pickup_days

SEND_FROM_HOUR = 9


class Reminder:
    def __init__(self, zip_code: str, api_key: str, gateway: str, state: Path, client: httpx.Client | None = None):
        pickup_days(zip_code)  # refuse a bad zip code at start, not at 9 a.m.
        self.zip_code = zip_code
        self.api_key = api_key
        self.url = gateway.rstrip("/") + "/notify"
        self.state = Path(state)
        self.client = client or httpx.Client(timeout=30)
        self.last_error: str | None = None

    def last_alerted(self) -> str | None:
        """The pickup date already alerted for, kept across restarts."""
        try:
            return json.loads(self.state.read_text())["pickup"]
        except (OSError, ValueError, KeyError):
            return None

    def check(self, now: datetime) -> bool:
        """Alert if ``now`` calls for it. True when an alert was sent."""
        tomorrow = now.date() + timedelta(days=1)
        days = pickup_days(self.zip_code, today=tomorrow)
        pickup = days["trash"]["next"]
        if now.hour < SEND_FROM_HOUR or pickup != tomorrow.isoformat() or self.last_alerted() == pickup:
            return False
        what = "Trash and recycling" if days["recycling"]["next"] == pickup else "Trash"
        message = {
            "title": f"{what} pickup tomorrow",
            "body": f"{what} pickup for {self.zip_code} is tomorrow, {tomorrow:%A, %B %d}. {NOTICE}",
            "type": "info",
        }
        try:
            response = self.client.post(self.url, json=message, headers={"Authorization": f"Bearer {self.api_key}"})
            response.raise_for_status()
        except httpx.HTTPError as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            self.last_error = f"The alert was not sent ({status or type(exc).__name__})."
            return False
        self.last_error = None
        self.state.parent.mkdir(parents=True, exist_ok=True)
        self.state.write_text(json.dumps({"pickup": pickup}))
        return True
