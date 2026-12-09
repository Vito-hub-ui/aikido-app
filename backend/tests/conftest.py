"""Fixture di test: DB SQLite temporaneo, migrazione Alembic reale + seed."""
from __future__ import annotations

import hashlib
import os
import pathlib
import sys
import tempfile

BACKEND_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Importante: le variabili d'ambiente vanno settate PRIMA di importare l'app
# (configSingleton legge l'ambiente all'import).
_TMP = pathlib.Path(tempfile.mkdtemp(prefix="aikodo-test-"))
os.environ["AIKODO_DATABASE_URL"] = f"sqlite:///{_TMP / 'test.db'}"
os.environ["AIKODO_CORS_ORIGINS"] = "http://localhost:5173,http://127.0.0.1:5173"
os.environ["AIKODO_SESSION_TTL_DAYS"] = "30"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import select, text  # noqa: E402

from app.db import SessionLocal, engine  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models import Option, Question, UserSession  # noqa: E402
import seed as seed_module  # noqa: E402

API = "/api/v1"

PASSWORD = "password123"


def _alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    return cfg


@pytest.fixture(scope="session", autouse=True)
def _database():
    """Crea lo schema con la migrazione reale e carica il seed una sola volta."""
    command.upgrade(_alembic_config(), "head")
    seed_module.run()
    yield
    command.downgrade(_alembic_config(), "base")


@pytest.fixture(autouse=True)
def _clean_user_data():
    """Isolamento: ogni test parte da tabelle transazionali vuote."""
    yield
    with engine.begin() as conn:
        for table in ("attempt_answers", "attempts", "journal_entries", "user_sessions", "users"):
            conn.execute(text(f"DELETE FROM {table}"))


@pytest.fixture()
def app():
    return create_app()


@pytest.fixture()
def client(app):
    with TestClient(app, base_url="http://testserver") as c:
        yield c


def register_payload(email: str = "oka@example.it", name: str = "Anna Rei", **over) -> dict:
    payload = {"name": name, "email": email, "password": PASSWORD}
    payload.update(over)
    return payload


def register_user(client: TestClient, email: str = "oka@example.it", **over) -> dict:
    resp = client.post(f"{API}/auth/register", json=register_payload(email=email, **over))
    assert resp.status_code == 201, resp.text
    return resp.json()


def login_user(client: TestClient, email: str = "oka@example.it", password: str = PASSWORD):
    resp = client.post(f"{API}/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()


def correct_answers(quiz_id: str) -> dict[str, str]:
    """Mappa question_id -> option_id corretta, letta dal DB (solo nei test)."""
    with SessionLocal() as db:
        rows = db.execute(
            select(Question.id, Option.id)
            .join(Option, Option.question_id == Question.id)
            .where(Question.quiz_id == quiz_id, Option.is_correct.is_(True))
        ).all()
    return dict(rows)


def all_answers(quiz_id: str) -> dict[str, list[str]]:
    with SessionLocal() as db:
        rows = db.execute(
            select(Question.id, Option.id).join(Option, Option.question_id == Question.id).where(
                Question.quiz_id == quiz_id
            )
        ).all()
    result: dict[str, list[str]] = {}
    for qid, oid in rows:
        result.setdefault(qid, []).append(oid)
    return result


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def assert_error(resp, status_code: int, code: str):
    """Involucro errore obbligatorio: mai `detail`, mai array grezzo FastAPI."""
    assert resp.status_code == status_code, resp.text
    body = resp.json()
    assert "detail" not in body, body
    assert "error" in body, body
    assert body["error"]["code"] == code, body
    assert isinstance(body["error"]["message"], str) and body["error"]["message"]
    if "fields" in body["error"]:
        assert isinstance(body["error"]["fields"], list)
        for f in body["error"]["fields"]:
            assert "loc" in f and "message" in f
    return body["error"]
