"""Catalogo tecniche con filtri categoria/grado."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from ..models import BELT_ORDER, TECHNIQUE_CATEGORIES, Technique, TechniqueBelt
from ..schemas import TechniqueOut, TechniqueSummary

router = APIRouter(prefix="/techniques", tags=["catalog"])


def _summary(tech: Technique) -> TechniqueSummary:
    return TechniqueSummary(
        id=tech.id,
        name=tech.name,
        kanji=tech.kanji,
        category=tech.category,
        subtitle=tech.subtitle,
        description=tech.description,
        belt_levels=[b.id for b in tech.belts],
    )


@router.get("", response_model=list[TechniqueSummary])
def list_techniques(
    category: str | None = None,
    belt_level: str | None = None,
    db: Session = Depends(get_db),
):
    fields: list[dict] = []
    if category is not None and category not in TECHNIQUE_CATEGORIES:
        fields.append(
            {
                "loc": ["query", "category"],
                "message": "Categoria non valida. Valori ammessi: "
                + ", ".join(TECHNIQUE_CATEGORIES)
                + ".",
            }
        )
    if belt_level is not None and belt_level not in BELT_ORDER:
        fields.append(
            {
                "loc": ["query", "belt_level"],
                "message": "Grado non valido. Valori ammessi: " + ", ".join(BELT_ORDER) + ".",
            }
        )
    if fields:
        raise ApiError(422, VALIDATION_ERROR, "Controlla i dati inseriti.", fields)

    stmt = select(Technique).order_by(Technique.name)
    if category:
        stmt = stmt.where(Technique.category == category)
    if belt_level:
        stmt = stmt.where(
            Technique.id.in_(select(TechniqueBelt.technique_id).where(TechniqueBelt.belt_id == belt_level))
        )
    return [_summary(t) for t in db.execute(stmt).scalars().all()]


@router.get("/{technique_id}", response_model=TechniqueOut)
def get_technique(technique_id: str, db: Session = Depends(get_db)):
    tech = db.get(Technique, technique_id)
    if tech is None:
        raise ApiError(404, NOT_FOUND, "Tecnica non trovata.")
    return TechniqueOut(
        id=tech.id,
        name=tech.name,
        kanji=tech.kanji,
        category=tech.category,
        subtitle=tech.subtitle,
        description=tech.description,
        belt_levels=[b.id for b in tech.belts],
        steps=list(tech.steps or []),
        tip=tech.tip,
    )
