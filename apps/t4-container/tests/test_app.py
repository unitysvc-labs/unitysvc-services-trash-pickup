from fastapi.testclient import TestClient

from app import create_app
from reminder import Reminder


def test_status_page_and_health(tmp_path):
    reminder = Reminder("78701", "secret-key", "https://gw.test", tmp_path / "s.json")
    client = TestClient(create_app(reminder))
    page = client.get("/")
    assert page.status_code == 200
    assert "78701" in page.text and "demo" in page.text.lower()
    assert "secret-key" not in page.text
    assert client.get("/health").json() == {"ok": True}
