"""Alert every enrolled customer the day before their pickup.

The app runs on the seller's own server. For each customer who is due it leases
a key that acts for them, sends ``notify`` with it, and returns the key.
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

    def sent(self) -> dict[str, str]:
        """``{enrollment id: pickup date already alerted}``, kept across restarts."""
        try:
            return json.loads(self.state.read_text())
        except FileNotFoundError:
            # Any other failure to read stops the run: going on would alert everyone again.
            return {}

    def record(self, enrollment_id: str, pickup: str) -> None:
        sent = self.sent() | {enrollment_id: pickup}
        self.state.parent.mkdir(parents=True, exist_ok=True)
        new = self.state.with_suffix(".new")
        new.write_text(json.dumps(sent))
        os.replace(new, self.state)

    def run(self, now: datetime) -> tuple[int, int]:
        """Alert whoever ``now`` calls for. Returns ``(sent, failed)``; one failure stops no one else."""
        if now.hour < SEND_FROM_HOUR:
            return 0, 0
        sent, failed = 0, 0
        already = self.sent()
        for enrollment in self.seller.enrollments.iter_all(service_id=self.service_id, status="active"):
            key = str(enrollment.id)
            try:
                message = self.due(enrollment, now)
                if message is None or already.get(key) == message[0]:
                    continue
                with self.seller.enrollments.lease_key(enrollment.id) as lease:
                    with self.customer(lease.apikey) as customer:
                        customer.dispatch("notify", json=message[1]).raise_for_status()
                    # Recorded before the key is returned: if returning it fails, the alert was still sent.
                    self.record(key, message[0])
                    sent += 1
            except Exception as exc:
                # The exception's name only: its text may carry the request and the customer's key.
                log.warning("Enrollment %s: not alerted (%s)", key, type(exc).__name__)
                failed += 1
        return sent, failed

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
