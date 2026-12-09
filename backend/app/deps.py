"""Dipendenze condivise: utente corrente dalla cookie-session."""
from __future__ import annotations

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .errors import UNAUTHORIZED, ApiError
from .models import User, UserSession
from .security import hash_session_token


def get_active_session(request: Request, db: Session) -> tuple[str, UserSession | None]:
    token = request.cookies.get(settings.cookie_name, "")
    if not token:
        return "", None
    session = db.execute(
        select(UserSession).where(UserSession.token_hash == hash_session_token(token))
    ).scalar_one_or_none()
    if session is None or not session.is_active:
        return token, None
    return token, session


def get_current_user(
    request: Request, db: Session = Depends(get_db)
) -> User:
    """Richiede sessione valida; altrimenti 401 con messaggio generico."""
    _token, session = get_active_session(request, db)
    if session is None:
        raise ApiError(401, UNAUTHORIZED, "Sessione non valida o scaduta. Accedi di nuovo.")
    user = db.get(User, session.user_id)
    if user is None:  # pragma: no cover - cascata rende improbabile
        raise ApiError(401, UNAUTHORIZED, "Sessione non valida o scaduta. Accedi di nuovo.")
    return user
