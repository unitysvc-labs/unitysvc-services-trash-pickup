from contextlib import contextmanager
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app import check, create_app
from responder import HELP, Responder


def message(offset: int, body: str, sender="customer", system=False):
    return SimpleNamespace(id=f"m{offset}", offset=offset, body=body, sender_type=sender, is_system=system)


class Seller:
    def __init__(self, rooms: dict[str, list], post_fails=False):
        self.messages = rooms  # {enrollment id: messages in its one room}
        self.post_fails = post_fails
        self.posted: dict[str, tuple[str, str]] = {}  # client_message_id -> (room, body)
        self.leased: list[str] = []
        self.enrollments = SimpleNamespace(iter_all=self.iter_all, lease_key=self.lease_key)
        self.rooms = SimpleNamespace(list=self.list_rooms, get=self.get, post=self.post)

    def iter_all(self, **filters):
        self.asked = filters
        return iter([SimpleNamespace(id=name) for name in self.messages])

    def list_rooms(self, enrollment):
        return SimpleNamespace(data=[SimpleNamespace(id=f"room-{enrollment}")])

    def get(self, room_id, after=0):
        rows = [m for m in self.messages[room_id.removeprefix("room-")] if m.offset > after]
        return SimpleNamespace(messages=SimpleNamespace(data=rows))

    def post(self, room_id, body, client_message_id, fallback):
        assert fallback is False
        if self.post_fails:
            raise RuntimeError("cannot post")
        self.posted.setdefault(client_message_id, (room_id, body))

    @contextmanager
    def lease_key(self, enrollment_id):
        self.leased.append(enrollment_id)
        yield SimpleNamespace(apikey=f"key-of-{enrollment_id}")


class Gateway:
    def __init__(self, status=202):
        self.status = status
        self.charges: list[tuple[str, str]] = []  # (idempotency key, apikey), every attempt

    @contextmanager
    def __call__(self, apikey):
        def dispatch(path, json, headers):
            assert path == "bill" and json["units"] == 1
            self.charges.append((headers["Idempotency-Key"], apikey))
            status = self.status

            def raise_for_status():
                if status >= 400:
                    raise RuntimeError(f"refused {apikey}")

            return SimpleNamespace(status_code=status, raise_for_status=raise_for_status)

        yield SimpleNamespace(dispatch=dispatch)


def responder(seller, gateway, tmp_path):
    return Responder(seller, "svc", gateway, tmp_path / "state.json")


def test_answers_and_charges_a_question_once(tmp_path):
    seller, gateway = Seller({"a": [message(1, "When is pickup in 78701?")]}), Gateway()
    assert responder(seller, gateway, tmp_path).run() == (1, 0)
    assert seller.asked == {"service_id": "svc", "status": "active"}
    room, body = seller.posted["reply-m1"]
    assert room == "room-a" and "78701" in body and "fictional" in body and "Automated" in body
    assert gateway.charges == [("a-m1", "key-of-a")]
    # A restart reads the state file and does nothing again.
    assert responder(seller, gateway, tmp_path).run() == (0, 0)
    assert len(gateway.charges) == 1


def test_help_text_costs_nothing(tmp_path):
    seller, gateway = Seller({"a": [message(1, "hello"), message(2, "call 5551234567")]}), Gateway()
    assert responder(seller, gateway, tmp_path).run() == (2, 0)
    assert seller.posted["reply-m1"][1] == HELP
    assert seller.leased == [] and gateway.charges == []


def test_only_the_customer_is_answered(tmp_path):
    others = [
        message(1, "78701", sender="seller"),
        message(2, "78701", sender="system", system=True),
        message(3, "/help 78701"),
    ]
    seller, gateway = Seller({"a": others}), Gateway()
    assert responder(seller, gateway, tmp_path).run() == (0, 0)
    assert seller.posted == {} and gateway.charges == []


def test_no_charge_when_the_reply_was_not_posted(tmp_path):
    seller, gateway = Seller({"a": [message(1, "78701")]}, post_fails=True), Gateway()
    one = responder(seller, gateway, tmp_path)
    assert one.run() == (0, 1)
    assert gateway.charges == []
    seller.post_fails = False
    assert one.run() == (1, 0)
    assert len(gateway.charges) == 1


def test_a_failed_charge_is_retried_under_the_same_key(tmp_path, caplog):
    seller, gateway = Seller({"a": [message(1, "78701")]}), Gateway(status=503)
    one = responder(seller, gateway, tmp_path)
    assert one.run() == (1, 1)
    assert "key-of-a" not in caplog.text
    gateway.status = 202
    assert one.run() == (0, 0)
    one.run()
    assert [c[0] for c in gateway.charges] == ["a-m1", "a-m1"]


def test_a_refused_charge_is_dropped(tmp_path):
    seller, gateway = Seller({"a": [message(1, "78701")], "b": [message(1, "78702")]}), Gateway(status=402)
    one = responder(seller, gateway, tmp_path)
    assert one.run() == (2, 0)
    one.run()
    assert len(gateway.charges) == 2


def test_health_reports_a_failed_run_without_customer_data(tmp_path):
    class Broken:
        def run(self):
            raise RuntimeError("secret-text")

    app = create_app(Broken())
    client = TestClient(app)
    assert client.get("/trash-pickup-help/health").status_code == 200
    check(Broken(), app.state.status)
    response = client.get("/trash-pickup-help/health")
    assert response.status_code == 503
    assert response.json() == {"ok": False}
