"""Modelli SQLAlchemy 2 (typed)."""
from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    TypeDecorator,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class UTCDateTime(TypeDecorator):
    """Conserva timestamp ISO 8601 con offset UTC fisso (+00:00)."""

    impl = String
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> str | None:
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat(timespec="microseconds")

    def process_result_value(self, value: str | None, dialect) -> datetime | None:
        if value is None:
            return None
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Categorie: cinture (gradi)
# ---------------------------------------------------------------------------

BELT_ORDER = ["6kyu", "5kyu", "4kyu", "3kyu", "2kyu", "1kyu", "shodan"]


class Belt(Base):
    __tablename__ = "belts"

    id: Mapped[str] = mapped_column(String(16), primary_key=True)
    name: Mapped[str] = mapped_column(String(40), nullable=False)
    color: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    hex: Mapped[str] = mapped_column(String(9), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)


# ---------------------------------------------------------------------------
# Utenti e sessioni
# ---------------------------------------------------------------------------


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    belt_level: Mapped[str] = mapped_column(
        ForeignKey("belts.id"), nullable=False, default="6kyu"
    )
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, default=utcnow)

    belt: Mapped[Belt] = relationship(lazy="joined")
    sessions: Mapped[list[UserSession]] = relationship(back_populates="user")


class UserSession(Base):
    """Sessione opaca: nel DB finisce solo l'hash SHA-256 del token."""

    __tablename__ = "user_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)

    user: Mapped[User] = relationship(back_populates="sessions")

    @property
    def is_active(self) -> bool:
        return self.revoked_at is None and self.expires_at > utcnow()


# ---------------------------------------------------------------------------
# Catalogo tecniche
# ---------------------------------------------------------------------------

TECHNIQUE_CATEGORIES = ["immobilizzazione", "proiezione", "armi", "ukemi"]


class Technique(Base):
    __tablename__ = "techniques"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)  # slug
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    kanji: Mapped[str] = mapped_column(String(40), nullable=False)
    category: Mapped[str] = mapped_column(String(24), nullable=False, index=True)
    subtitle: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    tip: Mapped[str] = mapped_column(Text, nullable=False)
    steps: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    belts: Mapped[list[Belt]] = relationship(
        secondary="technique_belts", lazy="selectin", order_by=Belt.position
    )


class TechniqueBelt(Base):
    __tablename__ = "technique_belts"
    __table_args__ = (UniqueConstraint("technique_id", "belt_id"),)

    technique_id: Mapped[str] = mapped_column(
        ForeignKey("techniques.id", ondelete="CASCADE"), primary_key=True
    )
    belt_id: Mapped[str] = mapped_column(ForeignKey("belts.id"), primary_key=True)


# ---------------------------------------------------------------------------
# Glossario
# ---------------------------------------------------------------------------


class GlossaryTerm(Base):
    __tablename__ = "glossary_terms"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)  # slug
    term: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    kanji: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    pronunciation: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    translation: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)


# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------


class Quiz(Base):
    __tablename__ = "quizzes"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)  # slug
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    level: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    questions: Mapped[list[Question]] = relationship(
        back_populates="quiz", lazy="selectin", order_by="Question.position"
    )


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)  # slug globale
    quiz_id: Mapped[str] = mapped_column(
        ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    quiz: Mapped[Quiz] = relationship(back_populates="questions")
    options: Mapped[list[Option]] = relationship(
        back_populates="question", lazy="selectin", order_by="Option.position"
    )


class Option(Base):
    __tablename__ = "options"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)  # slug globale
    question_id: Mapped[str] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    question: Mapped[Question] = relationship(back_populates="options")


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    quiz_id: Mapped[str] = mapped_column(ForeignKey("quizzes.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    correct: Mapped[int] = mapped_column(Integer, nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, default=utcnow)

    answers: Mapped[list["AttemptAnswer"]] = relationship(
        back_populates="attempt", lazy="selectin", cascade="all, delete-orphan"
    )


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    attempt_id: Mapped[str] = mapped_column(
        ForeignKey("attempts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id"), nullable=False)
    selected_option_id: Mapped[str] = mapped_column(ForeignKey("options.id"), nullable=False)
    correct_option_id: Mapped[str] = mapped_column(ForeignKey("options.id"), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)

    attempt: Mapped[Attempt] = relationship(back_populates="answers")


# ---------------------------------------------------------------------------
# Diario personale
# ---------------------------------------------------------------------------

FEELINGS = ["energico", "buono", "stanco", "concentrato"]


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    feeling: Mapped[str] = mapped_column(String(16), nullable=False)
    technique_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), nullable=False, default=utcnow, onupdate=utcnow
    )


def json_list_default(value: Any) -> list[str]:  # pragma: no cover - helper testuale
    return list(value or [])
