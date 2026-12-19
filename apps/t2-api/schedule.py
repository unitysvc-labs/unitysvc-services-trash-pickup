"""Fictional pickup schedule, derived from the zip code alone.

A real seller replaces ``pickup_days`` with a lookup in its own route data.
"""

import hashlib
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TIMEZONE = "America/Chicago"
NOTICE = "Demo data: this schedule is fictional. Do not rely on it for a real pickup."
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
_ZIP = re.compile(r"[0-9]{5}")


class InvalidZip(ValueError):
    pass


def today_local() -> date:
    return datetime.now(ZoneInfo(TIMEZONE)).date()


def pickup_days(zip_code: str, today: date | None = None) -> dict:
    """The next trash and recycling dates for ``zip_code``, today included."""
    if not _ZIP.fullmatch(zip_code):
        raise InvalidZip("A zip code is exactly five digits")
    today = today or today_local()
    digest = hashlib.sha256(zip_code.encode()).digest()
    weekday = digest[0] % len(WEEKDAYS)
    trash = today + timedelta(days=(weekday - today.weekday()) % 7)
    # Recycling is every other week; which week depends on the zip code.
    recycling = trash
    if (recycling.toordinal() // 7) % 2 != digest[1] % 2:
        recycling += timedelta(days=7)
    return {
        "zip": zip_code,
        "timezone": TIMEZONE,
        "weekday": WEEKDAYS[weekday],
        "trash": {"next": trash.isoformat(), "every": "week"},
        "recycling": {"next": recycling.isoformat(), "every": "2 weeks"},
        "notice": NOTICE,
    }
