from fastapi.testclient import TestClient

from app import create_app

AUTH = {"Authorization": "Bearer s3cret"}


def test_needs_the_seller_key():
    client = TestClient(create_app("s3cret"))
    assert client.get("/api/days?zip=78701").status_code == 401
    assert client.get("/api/days?zip=78701", headers={"Authorization": "Bearer nope"}).status_code == 401
    ok = client.get("/api/days?zip=78701", headers=AUTH)
    assert ok.status_code == 200
    assert ok.json()["zip"] == "78701"


def test_is_closed_when_no_key_is_configured():
    client = TestClient(create_app(None))
    assert client.get("/api/days?zip=78701", headers={"Authorization": "Bearer "}).status_code == 503


def test_bad_or_missing_zip_is_a_client_error():
    client = TestClient(create_app("s3cret"))
    assert client.get("/api/days?zip=abc", headers=AUTH).status_code == 400
    assert client.get("/api/days", headers=AUTH).status_code == 400
