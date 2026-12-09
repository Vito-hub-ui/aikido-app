"""POST /quizzes/{id}/attempts: grading server-side e validazioni."""
from .conftest import API, all_answers, assert_error, correct_answers, register_user


def _payload_from(quiz_id: str, override: dict[str, str] | None = None):
    correct = correct_answers(quiz_id)
    chosen = {qid: (override or {}).get(qid, oid) for qid, oid in correct.items()}
    return {"answers": [{"question_id": q, "option_id": o} for q, o in chosen.items()]}


def test_attempt_requires_auth(client):
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json=_payload_from("quiz-fondamenti")),
        401,
        "UNAUTHORIZED",
    )


def test_attempt_all_correct(client):
    register_user(client)
    quiz_id = "quiz-tecniche"
    payload = _payload_from(quiz_id)
    resp = client.post(f"{API}/quizzes/{quiz_id}/attempts", json=payload)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert set(body) == {"id", "quiz_id", "score", "correct", "total", "answers", "created_at"}
    assert (body["score"], body["correct"], body["total"]) == (100, 5, 5)
    assert body["quiz_id"] == quiz_id
    for a in body["answers"]:
        assert set(a) == {"question_id", "selected_option_id", "correct_option_id", "is_correct", "explanation"}
        assert a["is_correct"] is True
        assert a["explanation"]


def test_attempt_partial_score_rounded(client):
    register_user(client)
    quiz_id = "quiz-fondamenti"
    correct = correct_answers(quiz_id)
    qid_to_break = sorted(correct)[0]
    options = all_answers(quiz_id)[qid_to_break]
    wrong_option = next(o for o in options if o != correct[qid_to_break])
    payload = _payload_from(quiz_id, override={qid_to_break: wrong_option})
    body = client.post(f"{API}/quizzes/{quiz_id}/attempts", json=payload).json()
    assert (body["correct"], body["total"], body["score"]) == (4, 5, 80)
    broken = next(a for a in body["answers"] if a["question_id"] == qid_to_break)
    assert broken["is_correct"] is False
    assert broken["selected_option_id"] == wrong_option
    assert broken["correct_option_id"] == correct[qid_to_break]


def test_attempt_persisted(client):
    register_user(client)
    first = client.post(f"{API}/quizzes/quiz-glossario/attempts", json=_payload_from("quiz-glossario")).json()
    stats = client.get(f"{API}/stats").json()
    assert stats["quizzes_taken"] == 1
    assert stats["recent_quizzes"][0]["id"] == first["id"]


def test_attempt_unknown_quiz_404(client):
    register_user(client)
    assert_error(
        client.post(f"{API}/quizzes/quiz-xx/attempts", json={"answers": [{"question_id": "q", "option_id": "o"}]}),
        404,
        "NOT_FOUND",
    )


def test_attempt_missing_answers_validation(client):
    register_user(client)
    correct = correct_answers("quiz-fondamenti")
    partial = [{"question_id": q, "option_id": o} for q, o in list(correct.items())[:2]]
    err = assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json={"answers": partial}),
        422,
        "VALIDATION_ERROR",
    )
    assert any("mancante" in f["message"] for f in err["fields"])


def test_attempt_duplicate_question_rejected(client):
    register_user(client)
    correct = correct_answers("quiz-fondamenti")
    qid, oid = list(correct)[0], list(correct.values())[0]
    payload = _payload_from("quiz-fondamenti")
    payload["answers"][0] = {"question_id": qid, "option_id": oid}
    payload["answers"].append({"question_id": qid, "option_id": oid})
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json=payload), 422, "VALIDATION_ERROR"
    )


def test_attempt_foreign_question_rejected(client):
    register_user(client)
    payload = _payload_from("quiz-fondamenti")
    payload["answers"][0]["question_id"] = "q-t1"  # domanda di un altro quiz
    err = assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json=payload), 422, "VALIDATION_ERROR"
    )
    assert any("non appartenente" in f["message"] for f in err["fields"])


def test_attempt_foreign_option_rejected(client):
    register_user(client)
    payload = _payload_from("quiz-fondamenti")
    payload["answers"][0]["option_id"] = "q-t1-a"  # opzione di un'altra domanda
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json=payload), 422, "VALIDATION_ERROR"
    )


def test_attempt_empty_answers_rejected(client):
    register_user(client)
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json={"answers": []}),
        422,
        "VALIDATION_ERROR",
    )


def test_attempt_shape_errors_validation(client):
    register_user(client)
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json={"answers": [{"domanda": 1}]}),
        422,
        "VALIDATION_ERROR",
    )
    assert_error(
        client.post(f"{API}/quizzes/quiz-fondamenti/attempts", json={"risposte": []}),
        422,
        "VALIDATION_ERROR",
    )
