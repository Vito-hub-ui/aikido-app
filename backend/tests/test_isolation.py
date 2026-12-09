"""Due utenti simultanei: nessun cross-accesso a diario, quiz e statistiche."""
from .conftest import API, assert_error, register_payload
from fastapi.testclient import TestClient


def two_clients(app):
    ca = TestClient(app, base_url="http://testserver")
    cb = TestClient(app, base_url="http://testserver")
    ra = ca.post(f"{API}/auth/register", json=register_payload(email="anna@example.it", name="Anna"))
    rb = cb.post(f"{API}/auth/register", json=register_payload(email="bruno@example.it", name="Bruno"))
    assert ra.status_code == 201 and rb.status_code == 201
    return ca, cb, ra.json(), rb.json()


def test_journal_isolation(app):
    ca, cb, ua, ub = two_clients(app)
    entry = ca.post(f"{API}/journal", json={
        "date": "2026-12-02", "duration_minutes": 90, "feeling": "concentrato",
        "technique_ids": ["nikyo"], "notes": "Privato di Anna"}).json()
    assert entry["id"]

    # Bruno non vede nulla
    assert cb.get(f"{API}/journal").json() == []
    # e non può modificare/cancellare la voce di Anna: 404, senza rivelarne l'esistenza
    assert_error(cb.patch(f"{API}/journal/{entry['id']}", json={"feeling": "stanco"}), 404, "NOT_FOUND")
    assert_error(cb.delete(f"{API}/journal/{entry['id']}"), 404, "NOT_FOUND")
    # Anna invece può
    assert ca.patch(f"{API}/journal/{entry['id']}", json={"feeling": "stanco"}).status_code == 200


def test_stats_isolation(app):
    ca, cb, _, _ = two_clients(app)
    ca.post(f"{API}/journal", json={"date": "2026-12-03", "duration_minutes": 40, "feeling": "buono",
                                     "technique_ids": [], "notes": ""})
    # un tentativo di quiz per Anna
    from .conftest import correct_answers
    payload = {"answers": [{"question_id": q, "option_id": o} for q, o in correct_answers("quiz-glossario").items()]}
    assert ca.post(f"{API}/quizzes/quiz-glossario/attempts", json=payload).status_code == 201

    sa = ca.get(f"{API}/stats").json()
    sb = cb.get(f"{API}/stats").json()
    assert sa["sessions"] == 1 and sa["quizzes_taken"] == 1
    assert sb == {"sessions": 0, "total_minutes": 0, "quizzes_taken": 0, "recent_quizzes": []}


def test_profile_isolation(app):
    ca, cb, _, _ = two_clients(app)
    cb.patch(f"{API}/users/me", json={"belt_level": "2kyu"})
    assert ca.get(f"{API}/auth/me").json()["belt_level"] == "6kyu"
    assert cb.get(f"{API}/auth/me").json()["belt_level"] == "2kyu"
