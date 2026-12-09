"""Schemi Pydantic di input e output secondo docs/API_FASE_1.md."""
from __future__ import annotations

from datetime import date as DateType, datetime
from typing import Literal

from email_validator import EmailNotValidError, validate_email
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .models import BELT_ORDER, FEELINGS, TECHNIQUE_CATEGORIES


def normalizza_email(v: str) -> str:
    """Trim, minuscole e validazione RFC completa (email-validator).

    check_deliverability=False: nessuna query DNS. I domini riservati
    d'uso speciale (.invalid, .test, .local, .localhost) sono rifiutati,
    coerentemente con il vincolo 'mai inviare email' di fase 1.
    """
    v = v.strip().lower()
    try:
        return validate_email(v, check_deliverability=False).normalized or v
    except EmailNotValidError as exc:
        raise ValueError("Inserisci un indirizzo email valido.") from exc


def _orm(obj):  # pragma: no cover - scorciatoia
    return obj.__class__.__mro__  # non usata; from_attributes basta


# ---------------------------------------------------------------------------
# Input autenticazione / profilo
# ---------------------------------------------------------------------------


class RegisterInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
    belt_level: str = "6kyu"

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Il nome deve avere almeno 2 caratteri.")
        return v

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        return normalizza_email(v)

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        if v.strip() != v or " " in v:
            raise ValueError("La password non può iniziare o finire con spazi.")
        return v

    @field_validator("belt_level")
    @classmethod
    def _belt(cls, v: str) -> str:
        if v not in BELT_ORDER:
            raise ValueError("Grado di cintura non riconosciuto.")
        return v


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        return normalizza_email(v)

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        if not v:
            raise ValueError("Inserisci la password.")
        return v


class ProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=2, max_length=80)
    belt_level: str | None = None

    @field_validator("name")
    @classmethod
    def _name(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Il nome deve avere almeno 2 caratteri.")
        return v

    @field_validator("belt_level")
    @classmethod
    def _belt(cls, v: str | None) -> str | None:
        if v is not None and v not in BELT_ORDER:
            raise ValueError("Grado di cintura non riconosciuto.")
        return v

    @model_validator(mode="after")
    def _no_nulls_and_min_one(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"Il campo {field} non può essere nullo.")
        if self.name is None and self.belt_level is None:
            raise ValueError("Fornisci almeno un campo da aggiornare.")
        return self


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    belt_level: str
    created_at: datetime  # serializzato ISO 8601 con offset +00:00


class BeltOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    color: str
    description: str
    hex: str


class TechniqueSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    kanji: str
    category: str
    subtitle: str
    description: str
    belt_levels: list[str] = Field(default_factory=list)


class TechniqueOut(TechniqueSummary):
    steps: list[str]
    tip: str


class GlossaryTermOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    term: str
    kanji: str
    pronunciation: str
    translation: str
    category: str


class QuizListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    level: str
    description: str
    question_count: int


class OptionOut(BaseModel):
    """Opzione resa al client: MAI is_correct."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    text: str


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    prompt: str
    options: list[OptionOut]


class QuizDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    level: str
    description: str
    questions: list[QuestionOut]


# ---------------------------------------------------------------------------
# Quiz — invio tentativi
# ---------------------------------------------------------------------------


class AnswerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question_id: str
    option_id: str


class AttemptInput(BaseModel):
    answers: list[AnswerInput] = Field(min_length=1)


class AttemptAnswerOut(BaseModel):
    question_id: str
    selected_option_id: str
    correct_option_id: str
    is_correct: bool
    explanation: str = ""


class AttemptResult(BaseModel):
    id: str
    quiz_id: str
    score: int
    correct: int
    total: int
    answers: list[AttemptAnswerOut]
    created_at: str


class RecentQuizOut(BaseModel):
    id: str
    quiz_id: str
    score: int
    correct: int
    total: int
    created_at: str


class StatsOut(BaseModel):
    sessions: int
    total_minutes: int
    quizzes_taken: int
    recent_quizzes: list[RecentQuizOut]


# ---------------------------------------------------------------------------
# Diario
# ---------------------------------------------------------------------------


class JournalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: DateType
    duration_minutes: int = Field(ge=1, le=1440)
    feeling: Literal[tuple(FEELINGS)]  # type: ignore[arg-type]
    technique_ids: list[str] = Field(default_factory=list, max_length=20)
    notes: str = Field(default="", max_length=5000)

    @field_validator("technique_ids")
    @classmethod
    def _unique_ids(cls, v: list[str]) -> list[str]:
        cleaned = [item.strip() for item in v if item and item.strip()]
        if len(cleaned) != len(set(cleaned)):
            raise ValueError("Non ripetere la stessa tecnica.")
        if len(cleaned) > 20:
            raise ValueError("Massimo 20 tecniche per sessione.")
        return cleaned


class JournalPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: DateType | None = None
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    feeling: Literal[tuple(FEELINGS)] | None = None  # type: ignore[arg-type]
    technique_ids: list[str] | None = Field(default=None, max_length=20)
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("technique_ids")
    @classmethod
    def _unique_ids(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        cleaned = [item.strip() for item in v if item and item.strip()]
        if len(cleaned) != len(set(cleaned)):
            raise ValueError("Non ripetere la stessa tecnica.")
        if len(cleaned) > 20:
            raise ValueError("Massimo 20 tecniche per sessione.")
        return cleaned

    @model_validator(mode="after")
    def _no_nulls_and_min_one(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"Il campo {field} non può essere nullo.")
        if not self.model_fields_set:
            raise ValueError("Fornisci almeno un campo da aggiornare.")
        return self


class JournalEntryOut(BaseModel):
    id: str
    date: str
    duration_minutes: int
    feeling: str
    technique_ids: list[str]
    notes: str
    created_at: str
    updated_at: str

    @classmethod
    def from_orm_entry(cls, entry) -> "JournalEntryOut":
        return cls(
            id=entry.id,
            date=entry.date.isoformat(),
            duration_minutes=entry.duration_minutes,
            feeling=entry.feeling,
            technique_ids=list(entry.technique_ids or []),
            notes=entry.notes or "",
            created_at=entry.created_at.isoformat(),
            updated_at=entry.updated_at.isoformat(),
        )


__all__ = [
    "RegisterInput",
    "LoginInput",
    "ProfilePatch",
    "UserOut",
    "BeltOut",
    "TechniqueSummary",
    "TechniqueOut",
    "GlossaryTermOut",
    "QuizListItem",
    "OptionOut",
    "QuestionOut",
    "QuizDetail",
    "AnswerInput",
    "AttemptInput",
    "AttemptAnswerOut",
    "AttemptResult",
    "RecentQuizOut",
    "StatsOut",
    "JournalInput",
    "JournalPatch",
    "JournalEntryOut",
    "TECHNIQUE_CATEGORIES",
]
