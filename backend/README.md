# Aikido App — Backend API fase 1

FastAPI + SQLAlchemy 2 + Alembic + SQLite. Contratto: `../docs/API_FASE_1.md`.
Prefisso rotte: `/api/v1`. Autenticazione: sessione opaca in cookie
`aikodo_session` (HttpOnly, SameSite=Lax), nel DB solo l'hash SHA-256 del token.
Password con Argon2id (`pwdlib`). Nessun segreto versionato.

## Struttura

```text
backend/
├── app/                # pacchetti: main, config, db, models, schemas,
│   └── routers/        #   security, errors, deps + router
├── alembic/            # migrazioni (0001_initial.py)
├── data/               # DB SQLite locale (ignorato da git)
├── tests/              # pytest + TestClient
├── seed.py             # seed idempotente del catalogo
├── requirements.txt    # runtime
└── requirements-dev.txt# sviluppo/test
```

## Setup (venv locale)

```bash
cd backend
python3.12 -m venv .venv            # se assente (su questa macchina: pip
.venv/bin/python -m ensurepip 2>/dev/null || true   # bootstrap via get-pip.py)
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env                # opzionale, i default funzionano anche senza
```

## Comandi esatti (da `backend/`, venv attivo)

```bash
# Migrazione iniziale
.venv/bin/alembic upgrade head

# Seed catalogo (7 cinture, 14 tecniche, 40 termini, 3 quiz) — idempotente
.venv/bin/python seed.py

# Seed + account demo SOLO locale (password: env AIKODO_DEMO_PASSWORD o casuale mostrata)
.venv/bin/python seed.py --demo

# Avvio dev (solo manuale; i test non avviano server persistenti)
.venv/bin/uvicorn app.main:app --reload --port 8000

# Test
.venv/bin/python -m pytest -q
```

API docs locale: `http://127.0.0.1:8000/api/v1/docs`.

## Sicurezza implementata

- Cookie sessione: HttpOnly, SameSite=Lax, `Path=/api/v1`, `Secure` opzionale,
  revoca lato server (logout/scadenza), in DB solo `sha256(token)`.
- CORS con allowlist + verifica Header `Origin` su POST/PUT/PATCH/DELETE
  (403 `FORBIDDEN` se origine estranea); client non-browser possono omettere Origin.
- Ownership rigorosa su diario/statistiche/tentativi: record altrui → 404.
- Login non rivela se l'email esiste (stesso messaggio 401).
- Tutti gli errori (inclusi validazione, 404 di rotta, 405) usano l'involucro
  `{"error":{code,message,fields?}}`; mai `detail`.

## Limiti noti / fase 2

- Nessun rate limiting (`RATE_LIMITED` riservato nel contratto).
- SQLite monoutente-locale: per produzione servirà Postgres (invariato il codice SQLAlchemy).
- Sensei AI assente by-design (fase 2).
