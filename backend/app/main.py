"""Applicazione FastAPI Aikido App — fase 1."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from .config import settings
from .errors import FORBIDDEN, error_response
from .routers import auth, belts, glossary, journal, quizzes, stats, techniques, users
from .routers.health import router as health_router

API_PREFIX = "/api/v1"
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class OriginGuardMiddleware(BaseHTTPMiddleware):
    """Difesa CSRF coerente con i cookie: sui metodi unsafe l'Header Origin,
    se presente, deve essere l'origine stessa o uno degli host in allowlist.

    I browser inviano sempre Origin sulle richieste cross-site unsafe e anche
    su quelle same-site: richiederlo quando presente blocca i siti esterni.
    Client non browser (curl, test, integrazione server-side) possono ometterlo.
    """

    def __init__(self, app, allowed_origins: list[str]) -> None:
        super().__init__(app)
        self.allowed = {o.rstrip("/") for o in allowed_origins}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method in UNSAFE_METHODS:
            origin = request.headers.get("origin")
            if origin is not None:
                same_origin = f"{request.url.scheme}://{request.url.netloc}"
                if origin.rstrip("/") not in self.allowed and origin.rstrip("/") != same_origin:
                    return error_response(
                        403,
                        FORBIDDEN,
                        "Origine della richiesta non autorizzata.",
                    )
        return await call_next(request)


def create_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.app_name} API",
        description=f"API backend {settings.app_name} — fase 1.",
        version="1.0.0",
        docs_url=f"{API_PREFIX}/docs",
        redoc_url=None,
        openapi_url=f"{API_PREFIX}/openapi.json",
    )

    # L'ordine conta: l'ultimo middleware aggiunto è il più esterno.
    app.add_middleware(OriginGuardMiddleware, allowed_origins=settings.cors_origins)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )

    from .errors import register_error_handlers

    register_error_handlers(app)

    app.include_router(health_router, prefix=API_PREFIX)
    app.include_router(auth.router, prefix=API_PREFIX)
    app.include_router(users.router, prefix=API_PREFIX)
    app.include_router(belts.router, prefix=API_PREFIX)
    app.include_router(techniques.router, prefix=API_PREFIX)
    app.include_router(glossary.router, prefix=API_PREFIX)
    app.include_router(quizzes.router, prefix=API_PREFIX)
    app.include_router(journal.router, prefix=API_PREFIX)
    app.include_router(stats.router, prefix=API_PREFIX)
    return app


app = create_app()
