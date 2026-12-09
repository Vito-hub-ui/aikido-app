"""Diario personale: CRUD con ownership rigorosa."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from ..models import JournalEntry, Technique, User, utcnow
from ..schemas import JournalEntryOut, JournalInput, JournalPatch

router = APIRouter(prefix="/journal", tags=["journal"])


def _validate_technique_ids(ids: list[str], db: Session) -> None:
    if not ids:
        return
    known = set(db.execute(select(Technique.id)).scalars().all())
    unknown = [tid for tid in ids if tid not in known]
    if unknown:
        raise ApiError(
            422,
            VALIDATION_ERROR,
            "Controlla i dati inseriti.",
            [
                {
                    "loc": ["body", "technique_ids"],
                    "message": "Tecnica sconosciuta: " + ", ".join(unknown) + ".",
                }
            ],
        )


def _owned_entry(entry_id: str, user: User, db: Session) -> JournalEntry:
    """Record di altro utente = 404, senza rivelarne l'esistenza."""
    entry = db.execute(
        select(JournalEntry).where(JournalEntry.id == entry_id, JournalEntry.user_id == user.id)
    ).scalar_one_or_none()
    if entry is None:
        raise ApiError(404, NOT_FOUND, "Voce di diario non trovata.")
    return entry


@router.get("", response_model=list[JournalEntryOut])
def list_entries(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entries = (
        db.execute(
            select(JournalEntry)
            .where(JournalEntry.user_id == user.id)
            .order_by(JournalEntry.date.desc(), JournalEntry.created_at.desc())
        )
        .scalars()
        .all()
    )
    return [JournalEntryOut.from_orm_entry(e) for e in entries]


@router.post("", response_model=JournalEntryOut, status_code=status.HTTP_201_CREATED)
def create_entry(
    body: JournalInput,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _validate_technique_ids(body.technique_ids, db)
    entry = JournalEntry(
        user_id=user.id,
        date=body.date,
        duration_minutes=body.duration_minutes,
        feeling=body.feeling,
        technique_ids=body.technique_ids,
        notes=body.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return JournalEntryOut.from_orm_entry(entry)


@router.patch("/{entry_id}", response_model=JournalEntryOut)
def update_entry(
    entry_id: str,
    body: JournalPatch,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = _owned_entry(entry_id, user, db)
    changes = body.model_dump(exclude_unset=True)
    if "technique_ids" in changes:
        _validate_technique_ids(changes["technique_ids"] or [], db)
    for field, value in changes.items():
        setattr(entry, field, value)
    entry.updated_at = utcnow()
    db.commit()
    db.refresh(entry)
    return JournalEntryOut.from_orm_entry(entry)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = _owned_entry(entry_id, user, db)
    db.delete(entry)
    db.commit()
