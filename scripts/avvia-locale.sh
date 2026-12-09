#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT/backend"

if [[ ! -x .venv/bin/uvicorn ]]; then
  echo "Backend non preparato: segui prima le istruzioni in README.md." >&2
  exit 1
fi
if [[ ! -d "$ROOT/frontend/node_modules" ]]; then
  echo "Dipendenze frontend mancanti: esegui npm install in frontend/." >&2
  exit 1
fi

.venv/bin/alembic upgrade head
.venv/bin/python seed.py

.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
cd "$ROOT/frontend"
npm run dev -- --host 127.0.0.1 --port 5173 &
FRONTEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Aikido App: http://127.0.0.1:5173/ — API: http://127.0.0.1:8000/api/v1/health"
wait -n "$BACKEND_PID" "$FRONTEND_PID"
