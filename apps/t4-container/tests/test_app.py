from fastapi.testclient import TestClient

from app import app_from_env, create_app
from reminder import Reminder


def test_status_page_and_health(tmp_path):
    reminder = Reminder("78701", "secret-key", "https://gw.test", tmp_path / "s.json")
    client = TestClient(create_app(reminder))
    page = client.get("/")
    assert page.status_code == 200
    assert "78701" in page.text and "demo" in page.text.lower()
    assert "secret-key" not in page.text
    assert client.get("/health").json() == {"ok": True}


def test_unconfigured_instance_starts_and_says_what_is_missing(monkeypatch):
    monkeypatch.delenv("ZIP_CODE", raising=False)
    monkeypatch.delenv("UNITYSVC_API_KEY", raising=False)
    client = TestClient(app_from_env())
    assert client.get("/health").status_code == 200
    page = client.get("/").text
    assert "not set up" in page.lower()
    assert "ZIP_CODE" in page and "UNITYSVC_API_KEY" in page
