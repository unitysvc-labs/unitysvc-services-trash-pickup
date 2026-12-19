from contextlib import contextmanager
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from fastapi.testclient import TestClient

from alerts import Alerts
from app import check, create_app
from schedule import pickup_days

ZIP = "78701"
PICKUP = date.fromisoformat(pickup_days(ZIP)["trash"]["next"])
EVE = PICKUP - timedelta(days=1)


def at(day: date, hour: int = 9) -> datetime:
    return datetime(day.year, day.month, day.day, hour)


class Seller:
    def __init__(self, enrollments, return_fails=False):
        self.rows = enrollments
        self.return_fails = return_fails
        self.leased: list[str] = []
        self.returned: list[str] = []
        self.asked: dict = {}
        self.enrollments = self

    def iter_all(self, **filters):
        self.asked = filters
        return iter(self.rows)

    @contextmanager
    def lease_key(self, enrollment_id):
        self.leased.append(enrollment_id)
        try:
            yield SimpleNamespace(apikey=f"key-of-{enrollment_id}")
        finally:
            self.returned.append(enrollment_id)
        if self.return_fails:
            raise RuntimeError("could not return the key")


class Gateway:
    def __init__(self, refuse=(), bill_status=202):
        self.refuse = set(refuse)
        self.bill_status = bill_status
        self.sent: list[tuple[str, str, dict]] = []
        self.charges: list[tuple[str, str, dict]] = []  # (idempotency key, apikey, body), every attempt

    @contextmanager
    def __call__(self, apikey):
        def dispatch(path, json, headers=None):
            status = 200
            if path == "bill":
                self.charges.append((headers["Idempotency-Key"], apikey, json))
                status = self.bill_status

            def raise_for_status():
                if apikey in self.refuse or status >= 400:
                    raise RuntimeError(f"refused {apikey}")
                if path == "notify":
                    self.sent.append((apikey, path, json))

            return SimpleNamespace(status_code=status, raise_for_status=raise_for_status)

        yield SimpleNamespace(dispatch=dispatch)


def row(name: str, zip_code: str | None = ZIP):
    return SimpleNamespace(id=name, parameters={"zip": zip_code} if zip_code else None)


def test_alerts_the_due_customer_once(tmp_path):
    seller, gateway = Seller([row("a")]), Gateway()
    alerts = Alerts(seller, "svc", gateway, tmp_path / "state.json")
    assert alerts.run(at(EVE)) == (1, 0)
    assert seller.asked == {"service_id": "svc", "status": "active"}
    apikey, path, message = gateway.sent[0]
    assert (apikey, path) == ("key-of-a", "notify")
    assert ZIP in message["body"] and "fictional" in message["body"]
    assert seller.returned == ["a"]
    # A restart reads the state file, and no key is leased for someone already told.
    assert Alerts(seller, "svc", gateway, tmp_path / "state.json").run(at(EVE, 10)) == (0, 0)
    assert seller.leased == ["a"]


def test_no_key_is_leased_when_nothing_is_due(tmp_path):
    seller = Seller([row("a"), row("b", None), row("c", "bad")])
    alerts = Alerts(seller, "svc", Gateway(), tmp_path / "state.json")
    assert alerts.run(at(EVE, 8)) == (0, 0)
    assert alerts.run(at(EVE - timedelta(days=1))) == (0, 0)
    assert seller.leased == []


def test_one_failure_stops_no_one_else_and_is_retried(tmp_path, caplog):
    seller, gateway = Seller([row("a"), row("b")]), Gateway(refuse={"key-of-a"})
    alerts = Alerts(seller, "svc", gateway, tmp_path / "state.json")
    assert alerts.run(at(EVE)) == (1, 1)
    assert "key-of-a" not in caplog.text
    assert seller.returned == ["a", "b"]
    gateway.refuse.clear()
    assert alerts.run(at(EVE, 10)) == (1, 0)


def test_a_failed_key_return_does_not_send_twice(tmp_path):
    seller, gateway = Seller([row("a")], return_fails=True), Gateway()
    alerts = Alerts(seller, "svc", gateway, tmp_path / "state.json")
    alerts.run(at(EVE))
    alerts.run(at(EVE, 10))
    assert len(gateway.sent) == 1


def test_each_alert_is_charged_once(tmp_path):
    seller, gateway = Seller([row("a")]), Gateway()
    alerts = Alerts(seller, "svc", gateway, tmp_path / "state.json")
    alerts.run(at(EVE))
    alerts.run(at(EVE, 10))
    assert gateway.charges == [
        (f"a-{PICKUP}", "key-of-a", {"units": 1, "description": f"Trash pickup alert for {PICKUP}"})
    ]


def test_nothing_is_charged_for_an_alert_that_was_not_sent(tmp_path):
    seller, gateway = Seller([row("a")]), Gateway(refuse={"key-of-a"})
    assert Alerts(seller, "svc", gateway, tmp_path / "state.json").run(at(EVE)) == (0, 1)
    assert gateway.charges == []


def test_a_failed_charge_is_retried_without_a_second_alert(tmp_path):
    seller, gateway = Seller([row("a")]), Gateway(bill_status=503)
    alerts = Alerts(seller, "svc", gateway, tmp_path / "state.json")
    assert alerts.run(at(EVE)) == (1, 1)
    gateway.bill_status = 202
    # The next morning, before alert hours: the charge still goes through, under the same key.
    assert alerts.run(at(PICKUP, 3)) == (0, 0)
    assert [c[0] for c in gateway.charges] == [f"a-{PICKUP}"] * 2
    assert len(gateway.sent) == 1
    alerts.run(at(PICKUP, 4))
    assert len(gateway.charges) == 2


def test_a_refused_charge_is_dropped_and_others_still_run(tmp_path):
    for status in (402, 403, 422):
        seller, gateway = Seller([row("a"), row("b")]), Gateway(bill_status=status)
        alerts = Alerts(seller, "svc", gateway, tmp_path / f"{status}.json")
        assert alerts.run(at(EVE)) == (2, 0)
        alerts.run(at(EVE, 10))
        assert len(gateway.charges) == 2


def test_an_unreadable_state_file_sends_nothing(tmp_path):
    (tmp_path / "state.json").write_text("{not json")
    seller = Seller([row("a")])
    alerts = Alerts(seller, "svc", Gateway(), tmp_path / "state.json")
    status = {"ok": True}
    check(alerts, status)
    assert seller.leased == []


def test_health_reports_a_failed_run_without_customer_data(tmp_path):
    class Broken:
        def run(self, now):
            raise RuntimeError("seller key refused: secret-text")

    app = create_app(Broken())
    client = TestClient(app)
    assert client.get("/trash-pickup-alerts-paid/health").status_code == 200
    check(Broken(), app.state.status)
    response = client.get("/trash-pickup-alerts-paid/health")
    assert response.status_code == 503
    assert response.json() == {"ok": False}
