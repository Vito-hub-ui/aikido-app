"""Catalogo cinture."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Belt
from ..schemas import BeltOut

router = APIRouter(tags=["catalog"])


@router.get("/belts", response_model=list[BeltOut])
def list_belts(db: Session = Depends(get_db)):
    belts = db.execute(select(Belt).order_by(Belt.position)).scalars().all()
    return [BeltOut.model_validate(b) for b in belts]
