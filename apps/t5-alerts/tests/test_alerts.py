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
    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent: list[tuple[str, str, dict]] = []

    @contextmanager
    def __call__(self, apikey):
        def dispatch(path, json):
            def raise_for_status():
                if apikey in self.refuse:
                    raise RuntimeError(f"refused {apikey}")
                self.sent.append((apikey, path, json))

            return SimpleNamespace(raise_for_status=raise_for_status)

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
    assert client.get("/trash-pickup-alerts/health").status_code == 200
    check(Broken(), app.state.status)
    response = client.get("/trash-pickup-alerts/health")
    assert response.status_code == 503
    assert response.json() == {"ok": False}
