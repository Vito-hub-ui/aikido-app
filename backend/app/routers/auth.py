"""Registrazione, login, logout, me — sessioni opache in cookie."""
from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import get_active_session
from ..errors import CONFLICT, UNAUTHORIZED, ApiError
from ..models import User, UserSession, utcnow
from ..schemas import LoginInput, RegisterInput, UserOut
from ..security import generate_session_token, hash_password, hash_session_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

LOGIN_ERROR_MESSAGE = "Credenziali non valide. Controlla email e password."


def _issue_session(db: Session, user: User, response: Response) -> None:
    token = generate_session_token()
    now = utcnow()
    db.add(
        UserSession(
            user_id=user.id,
            token_hash=hash_session_token(token),
            created_at=now,
            expires_at=now + timedelta(days=settings.session_ttl_days),
        )
    )
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        max_age=settings.session_ttl_days * 24 * 3600,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path=settings.cookie_path,
    )


def _clear_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.cookie_name,
        path=settings.cookie_path,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterInput, request: Request, response: Response, db: Session = Depends(get_db)):
    existing = db.execute(select(User).where(User.email == body.email)).scalar_one_or_none()
    if existing is not None:
        raise ApiError(
            status.HTTP_409_CONFLICT,
            CONFLICT,
            "Email già registrata.",
            [{"loc": ["body", "email"], "message": "Email già registrata."}],
        )
    user = User(
        name=body.name,
        email=body.email,
        password_hash=hash_password(body.password),
        belt_level=body.belt_level,
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ApiError(status.HTTP_409_CONFLICT, CONFLICT, "Email già registrata.") from None
    _issue_session(db, user, response)
    db.commit()
    return UserOut.model_validate(user)


@router.post("/login", response_model=UserOut)
def login(body: LoginInput, request: Request, response: Response, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == body.email)).scalar_one_or_none()
    # Stesso messaggio per email sconosciuta e password errata: nessuna enumerazione.
    if user is None or not verify_password(body.password, user.password_hash):
        raise ApiError(status.HTTP_401_UNAUTHORIZED, UNAUTHORIZED, LOGIN_ERROR_MESSAGE)
    _issue_session(db, user, response)
    db.commit()
    return UserOut.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    """Idempotente: revoca la sessione se esiste, sempre 204 e cookie rimosso."""
    _token, session = get_active_session(request, db)
    if session is not None:
        session.revoked_at = utcnow()
        db.commit()
    _clear_cookie(response)


@router.get("/me", response_model=UserOut)
def me(request: Request, db: Session = Depends(get_db)):
    _token, session = get_active_session(request, db)
    if session is None:
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            UNAUTHORIZED,
            "Sessione non valida o scaduta. Accedi di nuovo.",
        )
    user = db.get(User, session.user_id)
    if user is None:  # pragma: no cover
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            UNAUTHORIZED,
            "Sessione non valida o scaduta. Accedi di nuovo.",
        )
    return UserOut.model_validate(user)
