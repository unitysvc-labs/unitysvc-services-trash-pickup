"""Answer residents' questions in their support room, and charge for each answer.

The app runs on the seller's own server. It reads new messages in each enrolled
customer's room, replies with the pickup dates for the zip code in the message,
and then charges one unit through ``bill`` with a leased key. No person answers.
"""

import json
import logging
import os
import re
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any

from schedule import NOTICE, pickup_days

# The customer cannot or will not pay: asking again cannot succeed.
REFUSED = {402, 403, 422}
ZIP = re.compile(r"(?<![0-9])[0-9]{5}(?![0-9])")
HELP = f"This is an automated reply. Send a five digit zip code to get its pickup dates. No charge for this message. {NOTICE}"
log = logging.getLogger("help")


def answer(question: str) -> tuple[str, bool]:
    """``(reply, whether it is charged)``. Only a reply with dates is charged."""
    found = ZIP.search(question)
    if not found:
        return HELP, False
    days = pickup_days(found[0])
    return (
        f"Automated reply. For {found[0]}, the next trash pickup is {days['trash']['next']} and the next "
        f"recycling pickup is {days['recycling']['next']}. {NOTICE}"
    ), True


class Responder:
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
        """``{enrollment id: {"after": {room id: offset}, "owed": [message ids]}}``, kept across restarts."""
        try:
            return json.loads(self.state.read_text())
        except FileNotFoundError:
            return {}

    def save(self, enrollment_id: str, record: dict) -> None:
        records = self.load() | {enrollment_id: record}
        self.state.parent.mkdir(parents=True, exist_ok=True)
        new = self.state.with_suffix(".new")
        new.write_text(json.dumps(records))
        os.replace(new, self.state)

    def run(self) -> tuple[int, int]:
        """Answer what is new. Returns ``(answered, failed)``; one failure stops no one else."""
        answered, failed = 0, 0
        records = self.load()
        for enrollment in self.seller.enrollments.iter_all(service_id=self.service_id, status="active"):
            key = str(enrollment.id)
            record = records.get(key, {"after": {}, "owed": []})
            try:
                for room in self.seller.rooms.list(enrollment=enrollment.id).data:
                    answered += self.answer_room(key, record, str(room.id))
                if record["owed"]:
                    self.collect(enrollment.id, record)
            except Exception as exc:
                # The exception's name only: its text may carry the request and the customer's key.
                log.warning("Enrollment %s: not finished (%s)", key, type(exc).__name__)
                failed += 1
        return answered, failed

    def answer_room(self, enrollment_id: str, record: dict, room_id: str) -> int:
        """Reply to each new message from the customer. Returns how many were answered."""
        seen = record["after"].get(room_id)
        page = self.seller.rooms.get(room_id, **({} if seen is None else {"after": seen})).messages
        answered = 0
        for message in page.data:
            # Only the customer: never our own replies, the platform's notices or room commands.
            if message.sender_type == "customer" and not message.is_system and not message.body.startswith("/"):
                reply, charged = answer(message.body)
                # The same id for the same question, so a retry posts nothing new.
                self.seller.rooms.post(room_id, body=reply, client_message_id=f"reply-{message.id}", fallback=False)
                if charged and str(message.id) not in record["owed"]:
                    record["owed"].append(str(message.id))
                answered += 1
            record["after"][room_id] = message.offset
            self.save(enrollment_id, record)
        return answered

    def collect(self, enrollment_id: Any, record: dict) -> None:
        """Charge the answers not yet charged; raises to try again later."""
        with self.seller.enrollments.lease_key(enrollment_id) as lease:
            with self.customer(lease.apikey) as customer:
                for message_id in list(record["owed"]):
                    response = customer.dispatch(
                        "bill",
                        json={"units": 1, "description": "Trash pickup answer"},
                        headers={"Idempotency-Key": f"{enrollment_id}-{message_id}"},
                    )
                    if response.status_code in REFUSED:
                        log.info("Enrollment %s: charge refused (%s)", enrollment_id, response.status_code)
                    else:
                        response.raise_for_status()
                    record["owed"].remove(message_id)
                    self.save(str(enrollment_id), record)
