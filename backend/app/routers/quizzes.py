"""Quiz: elenco e dettaglio senza risposte corrette; tentativi corretti lato server."""
from __future__ import annotations

import math

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from ..models import Attempt, AttemptAnswer, Option, Question, Quiz, User
from ..schemas import (
    AttemptInput,
    AttemptResult,
    OptionOut,
    QuestionOut,
    QuizDetail,
    QuizListItem,
)

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.get("", response_model=list[QuizListItem])
def list_quizzes(db: Session = Depends(get_db)):
    quizzes = db.execute(select(Quiz).order_by(Quiz.id)).scalars().all()
    counts = dict(
        db.execute(
            select(Question.quiz_id, func.count(Question.id)).group_by(Question.quiz_id)
        ).all()
    )
    return [
        QuizListItem(
            id=q.id,
            title=q.title,
            level=q.level,
            description=q.description,
            question_count=int(counts.get(q.id, 0)),
        )
        for q in quizzes
    ]


def _get_quiz_or_404(db: Session, quiz_id: str) -> Quiz:
    quiz = db.get(Quiz, quiz_id)
    if quiz is None:
        raise ApiError(404, NOT_FOUND, "Quiz non trovato.")
    return quiz


@router.get("/{quiz_id}", response_model=QuizDetail)
def get_quiz(quiz_id: str, db: Session = Depends(get_db)):
    quiz = _get_quiz_or_404(db, quiz_id)
    questions = sorted(quiz.questions, key=lambda q: q.position)
    return QuizDetail(
        id=quiz.id,
        title=quiz.title,
        level=quiz.level,
        description=quiz.description,
        questions=[
            QuestionOut(
                id=q.id,
                prompt=q.prompt,
                options=[OptionOut(id=o.id, text=o.text) for o in sorted(q.options, key=lambda o: o.position)],
            )
            for q in questions
        ],
    )


@router.post("/{quiz_id}/attempts", response_model=AttemptResult, status_code=status.HTTP_201_CREATED)
def submit_attempt(
    quiz_id: str,
    body: AttemptInput,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    quiz = _get_quiz_or_404(db, quiz_id)
    questions = {q.id: q for q in quiz.questions}
    options_by_question = {qid: {o.id: o for o in q.options} for qid, q in questions.items()}

    # --- validazioni semantiche sulle risposte -------------------------------
    fields: list[dict] = []
    seen: set[str] = set()
    selected: dict[str, str] = {}
    for index, answer in enumerate(body.answers):
        qid = answer.question_id.strip()
        oid = answer.option_id.strip()
        if qid not in questions:
            fields.append(
                {"loc": ["body", "answers", index, "question_id"], "message": "Domanda non appartenente a questo quiz."}
            )
            continue
        if qid in seen:
            fields.append(
                {"loc": ["body", "answers", index, "question_id"], "message": "Domanda già risposta."}
            )
            continue
        if oid not in options_by_question[qid]:
            fields.append(
                {"loc": ["body", "answers", index, "option_id"], "message": "Opzione non valida per la domanda."}
            )
            continue
        seen.add(qid)
        selected[qid] = oid

    missing = sorted(set(questions) - seen)
    for qid in missing:
        fields.append({"loc": ["body", "answers"], "message": f"Risposta mancante per la domanda {qid}."})

    if fields:
        raise ApiError(
            422,
            VALIDATION_ERROR,
            "Controlla le risposte inviate.",
            fields,
        )

    # --- grading -------------------------------------------------------------
    answer_rows = []
    correct = 0
    for qid in sorted(questions, key=lambda q: questions[q].position):
        question = questions[qid]
        chosen = options_by_question[qid][selected[qid]]
        right = next(o for o in question.options if o.is_correct)
        is_right = chosen.id == right.id
        correct += 1 if is_right else 0
        answer_rows.append(
            {
                "question_id": qid,
                "selected_option_id": chosen.id,
                "correct_option_id": right.id,
                "is_correct": is_right,
                "explanation": question.explanation or "",
            }
        )

    total = len(questions)
    score = int(math.floor(round((correct / total) * 100))) if total else 0

    attempt = Attempt(quiz_id=quiz.id, user_id=user.id, score=score, correct=correct, total=total)
    db.add(attempt)
    db.flush()
    for row in answer_rows:
        db.add(
            AttemptAnswer(
                attempt_id=attempt.id,
                question_id=row["question_id"],
                selected_option_id=row["selected_option_id"],
                correct_option_id=row["correct_option_id"],
                is_correct=row["is_correct"],
            )
        )
    db.commit()

    return AttemptResult(
        id=attempt.id,
        quiz_id=quiz.id,
        score=attempt.score,
        correct=attempt.correct,
        total=attempt.total,
        answers=answer_rows,
        created_at=attempt.created_at.isoformat(),
    )
