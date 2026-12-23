#!/usr/bin/env bash
# One-command local run: builds the React app if needed, migrates, serves everything on :8000.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-venv/bin/python}

if [ ! -f frontend/dist/index.html ] || [ "${REBUILD:-0}" = "1" ]; then
  (cd frontend && npm install --no-audit --no-fund && npm run build)
fi
"$PY" manage.py migrate --noinput
echo "Open http://127.0.0.1:8000/"
exec "$PY" manage.py runserver 127.0.0.1:8000
