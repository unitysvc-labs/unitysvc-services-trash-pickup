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


def test_no_zip_answers_with_usage_so_a_plain_probe_succeeds():
    client = TestClient(create_app("s3cret"))
    response = client.get("/api/days", headers=AUTH)
    assert response.status_code == 200
    assert "zip" in response.json()["usage"]
    assert client.get("/api/days").status_code == 401


def test_zip_in_the_path_wins_over_one_in_the_query():
    client = TestClient(create_app("s3cret"))
    assert client.get("/api/days/78701?zip=99999", headers=AUTH).json()["zip"] == "78701"
    assert client.get("/api/days/abc", headers=AUTH).status_code == 400
    assert client.get("/api/days/78701").status_code == 401
    assert client.get("/api/days/78701/99999", headers=AUTH).status_code == 404
