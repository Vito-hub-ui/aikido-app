"""Configurazione da variabili d'ambiente (nessun segreto reale versionato)."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "data"

# .env locale (ignorato da git); mai sovrascrive variabili già presenti.
load_dotenv(BACKEND_DIR / ".env", override=False)


def _csv(name: str, default: str) -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


class Settings:
    """Parametri runtime dell'applicazione."""

    def __init__(self) -> None:
        self.app_name: str = os.getenv("AIKODO_APP_NAME", "Aikido App")
        self.database_url: str = os.getenv(
            "AIKODO_DATABASE_URL", f"sqlite:///{DATA_DIR / 'aikodo.db'}"
        )
        # Origini ammesse per CORS e per la verifica dell'Header Origin.
        self.cors_origins: list[str] = _csv(
            "AIKODO_CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        )
        # Durata della sessione in giorni.
        self.session_ttl_days: int = int(os.getenv("AIKODO_SESSION_TTL_DAYS", "30"))
        # Cookie di sessione.
        self.cookie_name: str = os.getenv("AIKODO_COOKIE_NAME", "aikodo_session")
        self.cookie_path: str = os.getenv("AIKODO_COOKIE_PATH", "/api/v1")
        self.cookie_secure: bool = os.getenv("AIKODO_COOKIE_SECURE", "0") == "1"

settings = Settings()
