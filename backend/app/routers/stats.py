"""Statistiche dashboard dell'utente corrente."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..models import Attempt, JournalEntry, User
from ..schemas import RecentQuizOut, StatsOut

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=StatsOut)
def stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions, total_minutes = db.execute(
        select(func.count(JournalEntry.id), func.coalesce(func.sum(JournalEntry.duration_minutes), 0))
        .where(JournalEntry.user_id == user.id)
    ).one()
    quizzes_taken = db.execute(
        select(func.count(Attempt.id)).where(Attempt.user_id == user.id)
    ).scalar_one()
    recent = (
        db.execute(
            select(Attempt)
            .where(Attempt.user_id == user.id)
            .order_by(Attempt.created_at.desc())
            .limit(5)
        )
        .scalars()
        .all()
    )
    return StatsOut(
        sessions=int(sessions or 0),
        total_minutes=int(total_minutes or 0),
        quizzes_taken=int(quizzes_taken),
        recent_quizzes=[
            RecentQuizOut(
                id=a.id,
                quiz_id=a.quiz_id,
                score=a.score,
                correct=a.correct,
                total=a.total,
                created_at=a.created_at.isoformat(),
            )
            for a in recent
        ],
    )
