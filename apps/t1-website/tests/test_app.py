from fastapi.testclient import TestClient

from app import create_app


def test_serves_page_and_lookup_without_a_key():
    client = TestClient(create_app())
    page = client.get("/trash-pickup-days")
    assert page.status_code == 200
    assert "demo" in page.text.lower()
    assert client.get("/trash-pickup-days/days?zip=78701").json()["zip"] == "78701"


def test_bad_or_missing_zip_is_a_client_error():
    client = TestClient(create_app())
    assert client.get("/trash-pickup-days/days?zip=abc").status_code == 400
    assert client.get("/trash-pickup-days/days").status_code == 400


def test_lookup_is_rate_limited():
    client = TestClient(create_app(limit_per_minute=3))
    codes = [client.get("/trash-pickup-days/days?zip=78701").status_code for _ in range(5)]
    assert codes == [200, 200, 200, 429, 429]
