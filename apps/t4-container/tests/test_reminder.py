import json
from datetime import date, datetime, timedelta

import httpx
import pytest

from reminder import Reminder
from schedule import pickup_days

ZIP = "78701"
PICKUP = date.fromisoformat(pickup_days(ZIP, today=date(2026, 12, 19))["trash"]["next"])
EVE = PICKUP - timedelta(days=1)


def at(day, hour):
    return datetime(day.year, day.month, day.day, hour)


class Gateway:
    def __init__(self, status=200):
        self.status, self.requests = status, []

    def __call__(self, request):
        self.requests.append(request)
        return httpx.Response(self.status, json={})


def make(tmp_path, gateway):
    return Reminder(ZIP, "key-1", "https://gw.test", tmp_path / "state.json",
                    client=httpx.Client(transport=httpx.MockTransport(gateway)))


def test_notifies_the_day_before_with_the_enrollment_key(tmp_path):
    gateway = Gateway()
    assert make(tmp_path, gateway).check(at(EVE, 9)) is True
    request = gateway.requests[0]
    assert str(request.url) == "https://gw.test/notify"
    assert request.headers["Authorization"] == "Bearer key-1"
    message = json.loads(request.content)
    assert PICKUP.strftime("%A") in message["body"]
    assert "demo" in message["body"].lower()


@pytest.mark.parametrize("moment", [at(EVE, 8), at(PICKUP, 12), at(EVE - timedelta(days=1), 12)])
def test_stays_quiet_at_other_times(tmp_path, moment):
    gateway = Gateway()
    assert make(tmp_path, gateway).check(moment) is False
    assert gateway.requests == []


def test_alerts_once_per_pickup_even_after_a_restart(tmp_path):
    gateway = Gateway()
    make(tmp_path, gateway).check(at(EVE, 9))
    assert make(tmp_path, gateway).check(at(EVE, 20)) is False
    assert len(gateway.requests) == 1


def test_a_failed_send_is_retried(tmp_path):
    gateway = Gateway(status=500)
    reminder = make(tmp_path, gateway)
    assert reminder.check(at(EVE, 9)) is False
    assert "500" in reminder.last_error
    gateway.status = 200
    assert reminder.check(at(EVE, 10)) is True
    assert reminder.last_error is None


def test_bad_zip_fails_at_start(tmp_path):
    with pytest.raises(ValueError):
        Reminder("abc", "k", "https://gw.test", tmp_path / "s.json")
