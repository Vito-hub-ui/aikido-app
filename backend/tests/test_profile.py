"""PATCH /users/me."""
from .conftest import API, assert_error, register_user


def test_update_name_and_belt(client):
    register_user(client)
    resp = client.patch(f"{API}/users/me", json={"name": "Anna Nuov", "belt_level": "4kyu"})
    body = assert_not_error(resp, 200)
    assert body["name"] == "Anna Nuov"
    assert body["belt_level"] == "4kyu"


def assert_not_error(resp, status_code):
    assert resp.status_code == status_code, resp.text
    assert "error" not in resp.json()
    return resp.json()


def test_update_only_belt(client):
    register_user(client)
    resp = client.patch(f"{API}/users/me", json={"belt_level": "shodan"})
    assert resp.json()["belt_level"] == "shodan"


def test_update_requires_auth(client):
    assert_error(client.patch(f"{API}/users/me", json={"name": "Orfana"}), 401, "UNAUTHORIZED")


def test_update_empty_body_validation(client):
    register_user(client)
    assert_error(client.patch(f"{API}/users/me", json={}), 422, "VALIDATION_ERROR")


def test_update_null_value_rejected(client):
    register_user(client)
    assert_error(client.patch(f"{API}/users/me", json={"name": None}), 422, "VALIDATION_ERROR")


def test_update_invalid_belt(client):
    register_user(client)
    err = assert_error(client.patch(f"{API}/users/me", json={"belt_level": "blu"}), 422, "VALIDATION_ERROR")
    assert ("body", "belt_level") in [tuple(f["loc"]) for f in err["fields"]]


def test_update_name_too_short(client):
    register_user(client)
    assert_error(client.patch(f"{API}/users/me", json={"name": "A"}), 422, "VALIDATION_ERROR")
