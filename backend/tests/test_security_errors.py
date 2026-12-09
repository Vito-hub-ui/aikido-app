"""Involcri errore 404/405/JSON malformato, guard Origin, CORS, cookie."""
from .conftest import API, assert_error, register_payload, register_user


def test_unknown_route_404_envelope(client):
    err = assert_error(client.get(f"{API}/roba-che-non-esiste"), 404, "NOT_FOUND")
    assert isinstance(err["message"], str)


def test_root_not_found_envelope(client):
    resp = client.get("/")
    assert resp.status_code == 404
    assert "detail" not in resp.json()


def test_method_not_allowed_envelope(client):
    err = assert_error(client.get(f"{API}/auth/login"), 405, "METHOD_NOT_ALLOWED")
    assert err["message"]


def test_malformed_json_body_envelope(client):
    resp = client.post(f"{API}/auth/register", content="{nome: rotto",
                       headers={"content-type": "application/json"})
    assert_error(resp, 422, "VALIDATION_ERROR")


def test_origin_foreign_blocked_on_unsafe(client):
    resp = client.post(f"{API}/auth/register", json=register_payload(email="x@example.it"),
                       headers={"Origin": "http://malvagio.example"})
    assert_error(resp, 403, "FORBIDDEN")


def test_origin_allowed_configured(client):
    resp = client.post(f"{API}/auth/register", json=register_payload(email="y@example.it"),
                       headers={"Origin": "http://localhost:5173"})
    assert resp.status_code == 201
    assert "access-control-allow-origin" in {k.lower() for k in resp.headers}


def test_get_not_blocked_by_origin(client):
    resp = client.get(f"{API}/health", headers={"Origin": "http://malvagio.example"})
    assert resp.status_code == 200


def test_preflight_options_ok(client):
    resp = client.options(f"{API}/auth/login", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-credentials") == "true"


def test_error_envelope_shape_generic(client):
    register_user(client, email="dup2@example.it")
    resp = client.post(f"{API}/auth/register", json=register_payload(email="dup2@example.it"))
    body = resp.json()
    assert list(body) == ["error"]
    assert set(body["error"]) <= {"code", "message", "fields"}
