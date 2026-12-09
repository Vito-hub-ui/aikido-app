#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT/backend"
.venv/bin/python -m pytest -q
cd "$ROOT/frontend"
npm run test
npm run build
