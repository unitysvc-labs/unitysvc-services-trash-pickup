"""Alert every enrolled customer the day before their pickup, and charge for each alert.

The app runs on the seller's own server. For each customer who is due it leases
a key that acts for them, sends ``notify`` with it, charges one unit through
``bill``, and returns the key. The alert goes first: nobody pays for an alert
that was not sent.
"""

import json
import logging
import os
from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from schedule import NOTICE, InvalidZip, pickup_days

SEND_FROM_HOUR = 9
# The customer cannot or will not pay: asking again cannot succeed.
REFUSED = {402, 403, 422}
log = logging.getLogger("alerts")


class Alerts:
    """``seller`` is a ``unitysvc_sellers.Client``; ``customer`` opens a ``unitysvc.Client`` for a leased key."""

    def __init__(
        self,
        seller: Any,
        service_id: str,
        customer: Callable[[str], AbstractContextManager[Any]],
        state: Path,
    ):
        self.seller = seller
        self.service_id = service_id
        self.customer = customer
        self.state = Path(state)

    def load(self) -> dict[str, dict]:
        """``{enrollment id: {"alerted": date, "owed": [dates not yet charged]}}``, kept across restarts."""
        try:
            return json.loads(self.state.read_text())
        except FileNotFoundError:
            # Any other failure to read stops the run: going on would alert and charge everyone again.
            return {}

    def save(self, enrollment_id: str, record: dict) -> None:
        records = self.load() | {enrollment_id: record}
        self.state.parent.mkdir(parents=True, exist_ok=True)
        new = self.state.with_suffix(".new")
        new.write_text(json.dumps(records))
        os.replace(new, self.state)

    def run(self, now: datetime) -> tuple[int, int]:
        """Alert and charge whoever ``now`` calls for. Returns ``(sent, failed)``; one failure stops no one else.

        A charge that failed is tried again on later runs, at any hour, without sending the alert again.
        """
        sent, failed = 0, 0
        records = self.load()
        for enrollment in self.seller.enrollments.iter_all(service_id=self.service_id, status="active"):
            key = str(enrollment.id)
            try:
                record = records.get(key, {"alerted": None, "owed": []})
                message = self.due(enrollment, now) if now.hour >= SEND_FROM_HOUR else None
                if message and record["alerted"] == message[0]:
                    message = None
                if not message and not record["owed"]:
                    continue
                with self.seller.enrollments.lease_key(enrollment.id) as lease:
                    with self.customer(lease.apikey) as customer:
                        if message:
                            customer.dispatch("notify", json=message[1]).raise_for_status()
                            # Recorded before charging: whatever happens next, the alert is not sent again.
                            record = {"alerted": message[0], "owed": [*record["owed"], message[0]]}
                            self.save(key, record)
                            sent += 1
                        for pickup in list(record["owed"]):
                            self.charge(customer, key, pickup)
                            record["owed"].remove(pickup)
                            self.save(key, record)
            except Exception as exc:
                # The exception's name only: its text may carry the request and the customer's key.
                log.warning("Enrollment %s: not finished (%s)", key, type(exc).__name__)
                failed += 1
        return sent, failed

    def charge(self, customer: Any, enrollment_id: str, pickup: str) -> None:
        """Charge one alert. Returns if the charge was received or refused; raises to try again later."""
        response = customer.dispatch(
            "bill",
            json={"units": 1, "description": f"Trash pickup alert for {pickup}"},
            # The same key every time for this alert, so a retry cannot charge twice.
            headers={"Idempotency-Key": f"{enrollment_id}-{pickup}"},
        )
        if response.status_code in REFUSED:
            log.info("Enrollment %s: charge for %s refused (%s)", enrollment_id, pickup, response.status_code)
            return
        response.raise_for_status()

    def due(self, enrollment: Any, now: datetime) -> tuple[str, dict[str, str]] | None:
        """``(pickup date, message)`` if this customer's trash pickup is tomorrow."""
        parameters = enrollment.parameters
        parameters = parameters if isinstance(parameters, dict) else getattr(parameters, "additional_properties", {})
        zip_code = str(parameters.get("zip", ""))
        tomorrow = now.date() + timedelta(days=1)
        try:
            days = pickup_days(zip_code, today=tomorrow)
        except InvalidZip:
            log.warning("Enrollment %s has no usable zip code", enrollment.id)
            return None
        pickup = days["trash"]["next"]
        if pickup != tomorrow.isoformat():
            return None
        what = "Trash and recycling" if days["recycling"]["next"] == pickup else "Trash"
        return pickup, {
            "title": f"{what} pickup tomorrow",
            "body": f"{what} pickup for {zip_code} is tomorrow, {tomorrow:%A, %B %d}. {NOTICE}",
            "type": "info",
        }
