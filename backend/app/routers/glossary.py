"""Glossario con ricerca case-insensitive."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import GlossaryTerm
from ..schemas import GlossaryTermOut

router = APIRouter(prefix="/glossary", tags=["catalog"])


@router.get("", response_model=list[GlossaryTermOut])
def search_glossary(search: str | None = None, db: Session = Depends(get_db)):
    stmt = select(GlossaryTerm).order_by(func.lower(GlossaryTerm.term))
    if search and search.strip():
        pattern = f"%{search.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(GlossaryTerm.term).like(pattern),
                func.lower(GlossaryTerm.translation).like(pattern),
                func.lower(GlossaryTerm.category).like(pattern),
            )
        )
    return [GlossaryTermOut.model_validate(t) for t in db.execute(stmt).scalars().all()]
