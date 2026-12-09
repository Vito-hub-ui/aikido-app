"""GET /stats coerente con CRUD diario e tentativi quiz."""
from .conftest import API, correct_answers, register_user


def attempt_payload(quiz_id):
    return {"answers": [{"question_id": q, "option_id": o} for q, o in correct_answers(quiz_id).items()]}


def test_stats_empty_for_new_user(client):
    register_user(client)
    assert client.get(f"{API}/stats").json() == {
        "sessions": 0, "total_minutes": 0, "quizzes_taken": 0, "recent_quizzes": []}


def test_stats_requires_auth(client):
    from .conftest import assert_error
    assert_error(client.get(f"{API}/stats"), 401, "UNAUTHORIZED")


def test_stats_reflect_journal_crud(client):
    register_user(client)
    e1 = client.post(f"{API}/journal", json={"date": "2026-12-01", "duration_minutes": 30,
                        "feeling": "buono", "technique_ids": [], "notes": ""}).json()
    client.post(f"{API}/journal", json={"date": "2026-12-02", "duration_minutes": 45,
                    "feeling": "stanco", "technique_ids": [], "notes": ""})
    s = client.get(f"{API}/stats").json()
    assert (s["sessions"], s["total_minutes"]) == (2, 75)

    client.patch(f"{API}/journal/{e1['id']}", json={"duration_minutes": 60})
    s = client.get(f"{API}/stats").json()
    assert (s["sessions"], s["total_minutes"]) == (2, 105)

    client.delete(f"{API}/journal/{e1['id']}")
    s = client.get(f"{API}/stats").json()
    assert (s["sessions"], s["total_minutes"]) == (1, 45)


def test_stats_recent_quizzes_max_five_ordered(client):
    register_user(client)
    for _ in range(6):
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json=attempt_payload("quiz-fondamenti"))
    client.post(f"{API}/quizzes/quiz-glossario/attempts", json=attempt_payload("quiz-glossario"))
    s = client.get(f"{API}/stats").json()
    assert s["quizzes_taken"] == 7
    recent = s["recent_quizzes"]
    assert len(recent) == 5
    assert recent[0]["quiz_id"] == "quiz-glossario"
    assert recent == sorted(recent, key=lambda r: r["created_at"], reverse=True)
    for r in recent:
        assert set(r) == {"id", "quiz_id", "score", "correct", "total", "created_at"}
