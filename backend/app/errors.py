"""Formato errori unificato secondo docs/API_FASE_1.md.

Ogni risposta di errore è:
    {"error": {"code": "...", "message": "...", "fields": [...]}}

Non deve mai comparire la chiave "detail" né l'oggetto grezzo di FastAPI.
"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("aikodo.errors")

# Codici minimi previsti dal contratto.
VALIDATION_ERROR = "VALIDATION_ERROR"
UNAUTHORIZED = "UNAUTHORIZED"
FORBIDDEN = "FORBIDDEN"
NOT_FOUND = "NOT_FOUND"
CONFLICT = "CONFLICT"
RATE_LIMITED = "RATE_LIMITED"
INTERNAL_ERROR = "INTERNAL_ERROR"
METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"


class ApiError(Exception):
    """Errore applicativo con codice, messaggio e (opzionali) campi."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        fields: list[dict[str, Any]] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.fields = fields or []
        self.headers = headers
        super().__init__(message)


def error_response(
    status_code: int,
    code: str,
    message: str,
    fields: list[dict[str, Any]] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    payload: dict[str, Any] = {"error": {"code": code, "message": message}}
    if fields:
        payload["error"]["fields"] = fields
    return JSONResponse(status_code=status_code, content=payload, headers=headers)


# ---------------------------------------------------------------------------
# Traduzione in italiano degli errori strutturali di Pydantic/FastAPI
# ---------------------------------------------------------------------------

_GENERIC_MESSAGES = {
    "missing": "Campo obbligatorio.",
    "value_error.missing": "Campo obbligatorio.",
    "int_type": "Numero intero non valido.",
    "string_type": "Testo non valido.",
    "bool_type": "Valore booleano non valido.",
    "float_type": "Numero non valido.",
    "json_invalid": "Corpo della richiesta non valido.",
    "jsondecode": "Corpo della richiesta non valido.",
    "model_attributes_type": "Struttura dell'oggetto non valida.",
    "list_type": "Elenco non valido.",
    "extra_forbidden": "Campo non riconosciuto.",
    "string_too_short": "Valore troppo corto.",
    "string_too_long": "Valore troppo lungo.",
}


def _friendly_message(error: dict[str, Any]) -> str:
    msg = str(error.get("msg", ""))
    # I ValueError sollevati dai validatori sono già messaggi in italiano.
    if error.get("type") == "value_error" and msg and not msg.startswith("Value error, "):
        return msg
    if msg.startswith("Value error, "):
        return msg[len("Value error, ") :]
    etype = str(error.get("type", ""))
    if etype in _GENERIC_MESSAGES:
        return _GENERIC_MESSAGES[etype]
    if etype in ("too_short", "too_long"):
        return "Numero di elementi non valido."
    if etype in ("string_too_short", "string_too_long"):
        return _GENERIC_MESSAGES[etype]
    if etype.startswith(("greater_than", "less_than", "int_range", "value_error.int")):
        return "Valore fuori dall'intervallo consentito."
    return "Valore non valido."


def _normalize_loc(loc: list[Any]) -> list[Any]:
    """Mantieni ['body'|'query'|'path'|'header', ...]; scarta 'json'."""
    parts = [p for p in loc if p != "json"]
    if not parts:
        parts = ["body"]
    return parts


def validation_fields(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {"loc": _normalize_loc(list(e.get("loc", []))), "message": _friendly_message(e)}
        for e in errors
    ]


# Mappa stato HTTP -> codice contratto per errori generati dal framework.
_STATUS_TO_CODE = {
    status.HTTP_400_BAD_REQUEST: VALIDATION_ERROR,
    status.HTTP_401_UNAUTHORIZED: UNAUTHORIZED,
    status.HTTP_403_FORBIDDEN: FORBIDDEN,
    status.HTTP_404_NOT_FOUND: NOT_FOUND,
    status.HTTP_405_METHOD_NOT_ALLOWED: METHOD_NOT_ALLOWED,
    status.HTTP_409_CONFLICT: CONFLICT,
    422: VALIDATION_ERROR,
    status.HTTP_429_TOO_MANY_REQUESTS: RATE_LIMITED,
}

_STATUS_TO_MESSAGE = {
    status.HTTP_400_BAD_REQUEST: "Richiesta non valida.",
    status.HTTP_401_UNAUTHORIZED: "Autenticazione richiesta.",
    status.HTTP_403_FORBIDDEN: "Accesso negato.",
    status.HTTP_404_NOT_FOUND: "Risorsa non trovata.",
    status.HTTP_405_METHOD_NOT_ALLOWED: "Metodo non consentito per questa risorsa.",
    status.HTTP_409_CONFLICT: "Conflitto con lo stato attuale.",
    422: "Controlla i dati inseriti.",
    status.HTTP_429_TOO_MANY_REQUESTS: "Troppe richieste, riprova più tardi.",
}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return error_response(exc.status_code, exc.code, exc.message, exc.fields, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def _request_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return error_response(
            422,
            VALIDATION_ERROR,
            "Controlla i dati inseriti.",
            validation_fields(list(exc.errors())),
        )

    @app.exception_handler(ValidationError)
    async def _model_validation_error(
        _request: Request, exc: ValidationError
    ) -> JSONResponse:
        return error_response(
            422,
            VALIDATION_ERROR,
            "Controlla i dati inseriti.",
            validation_fields(list(exc.errors())),
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http_exception(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code = _STATUS_TO_CODE.get(exc.status_code, INTERNAL_ERROR)
        message = _STATUS_TO_MESSAGE.get(exc.status_code, "Errore imprevisto.")
        headers = getattr(exc, "headers", None)
        return error_response(exc.status_code, code, message, None, headers)

    @app.exception_handler(Exception)
    async def _unhandled(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Errore non gestito: %s", exc)
        return error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR, INTERNAL_ERROR, "Errore interno del server."
        )
