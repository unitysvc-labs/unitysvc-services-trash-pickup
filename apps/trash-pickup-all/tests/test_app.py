import pytest
from fastapi.testclient import TestClient

from app import Worker, app_from_env, check, create_app

AUTH = {"Authorization": "Bearer k"}


def test_website_needs_no_key_and_is_rate_limited():
    client = TestClient(create_app("k", web_limit=2))
    assert "/trash-pickup-all/days?zip=" in client.get("/trash-pickup-all").text
    codes = [client.get("/trash-pickup-all/days?zip=78701").status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_api_needs_the_sellers_key():
    client = TestClient(create_app("k"))
    url = "/trash-pickup-all/api/days?zip=78701"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=AUTH).json()["zip"] == "78701"
    assert TestClient(create_app(None)).get(url, headers=AUTH).status_code == 503


def test_health_fails_when_either_worker_fails():
    def broken():
        raise RuntimeError("secret detail")

    workers = [Worker("alerts", lambda: (1, 0), 900), Worker("help", broken, 10)]
    app = create_app("k", workers)
    for worker in workers:
        check(worker, app.state.status)
    response = TestClient(app).get("/trash-pickup-all/health")
    assert response.status_code == 503
    assert response.json() == {"ok": False, "alerts": True, "help": False}


@pytest.mark.parametrize("missing", ["UNITYSVC_SELLER_API_KEY", "SERVICE_ID"])
def test_workers_need_the_seller_key_and_service_id(monkeypatch, missing):
    monkeypatch.setenv("UNITYSVC_SELLER_API_KEY", "x")
    monkeypatch.setenv("SERVICE_ID", "s")
    monkeypatch.delenv(missing)
    with pytest.raises(KeyError):
        app_from_env()
