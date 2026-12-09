# Aikido App

Applicazione locale per accompagnare lo studio dell’Aikido con tecniche, glossario, diario di pratica, quiz e profilo. Ricostruita da zero con un’architettura separata frontend/backend.

> **Stato:** fase 1 completata e collaudata in locale. Sensei AI previsto nella fase successiva. Nessuna pubblicazione GitHub o online è stata effettuata.

## Stack

- **Frontend:** React, TypeScript, Vite, React Router, TanStack Query, CSS e font locali.
- **Backend:** FastAPI, SQLAlchemy 2, Alembic, SQLite, Pydantic.
- **Autenticazione:** sessioni opache in cookie HttpOnly/SameSite=Lax; nessun token in `localStorage`; password Argon2id.
- **Test:** pytest, Vitest e Testing Library.

## Avvio rapido

Prerequisiti: Node.js 22 o versione compatibile con `frontend/package.json`, Python 3.12 e npm.

### 1. Backend

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/python -m ensurepip
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/alembic upgrade head
.venv/bin/python seed.py
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Su questa macchina il venv è già preparato: sono sufficienti migrazione, seed e comando Uvicorn. Se `ensurepip` non è disponibile in una nuova installazione, installare pip nel venv con gli strumenti Python del proprio sistema.

### 2. Frontend

In un secondo terminale:

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Aprire **http://127.0.0.1:5173/** e creare un account locale. Il proxy Vite inoltra `/api` al backend sulla porta 8000.

### Script unico

Dopo la prima installazione delle dipendenze:

```bash
./scripts/avvia-locale.sh
```

Lo script esegue migrazione e seed idempotente, avvia entrambi i server e li arresta alla chiusura.

## Verifica

```bash
./scripts/verifica.sh
```

Oppure separatamente:

```bash
cd backend && .venv/bin/python -m pytest -q
cd frontend && npm run test && npm run build
```

## Struttura

```text
aikido-app/
├── backend/            # API, migrazioni, seed e test
├── frontend/           # React e test/build
├── docs/               # architettura, contratto API e collaudi
├── scripts/            # avvio e verifica locale
├── AUDIT_INIZIALE_2026-12-09.md
└── VERIFICA_FUNZIONI_INTERNE_2026-12-09.md
```

I due documenti Markdown nella radice descrivono la **vecchia anteprima Emergent** e sono conservati solo come riferimento storico; non documentano il nuovo codice.

## Documenti principali

- [Architettura](docs/ARCHITETTURA.md)
- [Contratto API fase 1](docs/API_FASE_1.md)
- [Piano di lavoro](docs/PIANO_LAVORO.md)
- [Checklist di collaudo](docs/COLLAUDO_FASE_1.md)
- [Collaudo integrazione](docs/COLLAUDO_INTEGRAZIONE_2026-12-09.md)
- [Consegna e verifica fase 1](docs/CONSEGNA_FASE_1.md)

## Dati e segreti

Il database `backend/data/aikodo.db`, i file `.env`, le dipendenze e gli output di build sono ignorati da Git. `.env.example` contiene soltanto configurazioni di esempio. Non inserire password, chiavi API o dati reali nel repository.

## Roadmap

- Completare collaudo integrato e build di produzione della fase 1.
- Aggiungere test E2E e rifiniture di accessibilità/prestazioni.
- Sviluppare separatamente Sensei AI e profilo avanzato nella fase 2.
- Valutare la pubblicazione su GitHub soltanto dopo revisione finale ed esplicita conferma dell’utente.
