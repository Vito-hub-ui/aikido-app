"""Registrazione, login, me, logout, formato errori, sessioni."""
import pytest

from .conftest import API, PASSWORD, assert_error, login_user, register_payload, register_user


def test_register_creates_user_and_session_cookie(client):
    body = register_user(client)
    assert set(body) == {"id", "name", "email", "belt_level", "created_at"}
    assert body["email"] == "oka@example.it"
    assert body["belt_level"] == "6kyu"
    assert "password" not in str(body) and "token" not in str(body).lower()
    # sessione già attiva dopo la registrazione
    assert client.get(f"{API}/auth/me").status_code == 200
    # verifichiamo i flag del cookie dal flusso login
    resp = client.post(f"{API}/auth/login", json={"email": "oka@example.it", "password": PASSWORD})
    set_cookie = resp.headers["set-cookie"]
    assert "aikodo_session=" in set_cookie
    assert "HttpOnly" in set_cookie
    assert "SameSite=lax" in set_cookie
    assert "Path=/api/v1" in set_cookie


def test_register_duplicate_email_conflict(client):
    register_user(client, email="dup@example.it")
    resp = client.post(f"{API}/auth/register", json=register_payload(email="dup@example.it"))
    err = assert_error(resp, 409, "CONFLICT")
    assert "già registrata" in err["message"].lower()


def test_register_validation_error_format(client):
    resp = client.post(
        f"{API}/auth/register",
        json={"name": "A", "email": "non-una-email", "password": "corta"},
    )
    err = assert_error(resp, 422, "VALIDATION_ERROR")
    locs = [tuple(f["loc"]) for f in err["fields"]]
    assert ("body", "name") in locs
    assert ("body", "email") in locs
    assert ("body", "password") in locs
    for f in err["fields"]:
        assert isinstance(f["message"], str) and f["message"]


def test_register_rejects_unknown_fields(client):
    resp = client.post(f"{API}/auth/register", json={**register_payload(), "admin": True})
    assert_error(resp, 422, "VALIDATION_ERROR")


def test_register_invalid_belt(client):
    resp = client.post(f"{API}/auth/register", json=register_payload(belt_level="10kyu"))
    err = assert_error(resp, 422, "VALIDATION_ERROR")
    assert ("body", "belt_level") in [tuple(f["loc"]) for f in err["fields"]]


def test_login_wrong_credentials_generic_message(client):
    register_user(client, email="esiste@example.it")
    r1 = client.post(f"{API}/auth/login", json={"email": "esiste@example.it", "password": "sbagliata123"})
    r2 = client.post(f"{API}/auth/login", json={"email": "inesistente@example.it", "password": "qualsiasi123"})
    assert_error(r1, 401, "UNAUTHORIZED")
    err2 = assert_error(r2, 401, "UNAUTHORIZED")
    # nessuna enumerazione: stesso messaggio
    assert r1.json()["error"]["message"] == err2["message"]


def test_login_logout_flow(client):
    register_user(client)
    user = login_user(client)
    assert user["email"] == "oka@example.it"
    assert client.get(f"{API}/auth/me").status_code == 200
    resp = client.post(f"{API}/auth/logout")
    assert resp.status_code == 204
    assert resp.content == b""
    assert client.get(f"{API}/auth/me").status_code == 401
    # logout idempotente
    assert client.post(f"{API}/auth/logout").status_code == 204


def test_me_requires_session(client):
    assert_error(client.get(f"{API}/auth/me"), 401, "UNAUTHORIZED")


def test_revoked_session_is_rejected(client):
    register_user(client)
    token = client.cookies.get("aikodo_session")
    assert token
    client.post(f"{API}/auth/logout")
    # riutilizzando il token revocato deve essere 401
    from app.db import SessionLocal
    from app.models import UserSession
    from sqlalchemy import select

    with SessionLocal() as db:
        rows = db.execute(select(UserSession)).scalars().all()
    assert len(rows) == 1
    assert rows[0].revoked_at is not None
    resp = client.get(f"{API}/auth/me", headers={"Cookie": f"aikodo_session={token}"})
    assert resp.status_code == 401


def test_expired_session_is_rejected(client):
    from datetime import timedelta

    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import UserSession, utcnow

    register_user(client)
    with SessionLocal() as db:
        session = db.execute(select(UserSession)).scalars().one()
        session.expires_at = utcnow() - timedelta(days=1)
        db.commit()
    assert_error(client.get(f"{API}/auth/me"), 401, "UNAUTHORIZED")


def test_db_stores_only_token_hash(client):
    register_user(client)
    token = client.cookies.get("aikodo_session")
    from app.db import SessionLocal
    from app.models import UserSession
    from sqlalchemy import select

    with SessionLocal() as db:
        rows = db.execute(select(UserSession)).scalars().all()
    hashes = [r.token_hash for r in rows]
    assert token not in hashes
    from .conftest import sha256
    assert sha256(token) in hashes
    assert all(len(h) == 64 for h in hashes)


def test_password_never_stored_in_plaintext(client):
    register_user(client)
    from app.db import SessionLocal
    from app.models import User
    from sqlalchemy import select

    with SessionLocal() as db:
        user = db.execute(select(User)).scalars().one()
    assert PASSWORD not in user.password_hash
    assert user.password_hash.startswith("$argon2")


# ---------------------------------------------------------------------------
# Validazione email con email-validator (domini riservati rifiutati, niente DNS)
# ---------------------------------------------------------------------------

def test_register_rejects_reserved_invalid_domain(client):
    for bad in ("anna@dominio.invalid", "anna@dominio.test", "anna@host.local"):
        err = assert_error(
            client.post(f"{API}/auth/register", json=register_payload(email=bad)),
            422,
            "VALIDATION_ERROR",
        )
        assert ("body", "email") in [tuple(f["loc"]) for f in err["fields"]]
        assert any("email valido" in f["message"] for f in err["fields"])


def test_register_rejects_malformed(client):
    for bad in ("senza-at", "a@b", "a b@c.it", "a@@b.it", "a@b..it"):
        assert_error(
            client.post(f"{API}/auth/register", json=register_payload(email=bad)),
            422,
            "VALIDATION_ERROR",
        )


def test_email_normalization_case_and_spaces(client):
    payload = register_payload(email="  Anna.MaRia@DojoAzzurro.IT  ", name="Anna Maria")
    body = assert_not_error_payload(client.post(f"{API}/auth/register", json=payload))
    assert body["email"] == "anna.maria@dojoazzurro.it"

    # login tollerante a maiuscole/spazi sulla stessa identità
    resp = client.post(f"{API}/auth/logout")
    assert resp.status_code == 204
    login = client.post(
        f"{API}/auth/login", json={"email": "ANNA.MARIA@dojoazzurro.IT ", "password": PASSWORD}
    )
    assert login.status_code == 200, login.text
    assert login.json()["email"] == "anna.maria@dojoazzurro.it"


def test_duplicate_detected_after_normalization(client):
    register_user(client, email="dup@DojoAzzurro.IT")
    resp = client.post(f"{API}/auth/register", json=register_payload(email=" DUP@dojoazzurro.it "))
    assert_error(resp, 409, "CONFLICT")


def assert_not_error_payload(resp):
    assert resp.status_code == 201, resp.text
    assert "error" not in resp.json()
    return resp.json()


def test_login_invalid_email_format_returns_422_envelope(client):
    register_user(client, email="regolare@dojoazzurro.it")
    for bad in ("non-una-email", "chi@dominio.invalid"):
        resp = client.post(f"{API}/auth/login", json={"email": bad, "password": PASSWORD})
        err = assert_error(resp, 422, "VALIDATION_ERROR")
        assert ("body", "email") in [tuple(f["loc"]) for f in err["fields"]]
