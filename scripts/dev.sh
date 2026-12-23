#!/usr/bin/env bash
# Live-reload development: Django on :8000 (API) and Vite on :5173 (UI, proxies /api).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-venv/bin/python}
"$PY" manage.py migrate --noinput
"$PY" manage.py runserver 127.0.0.1:8000 &
DJANGO_PID=$!
trap 'kill $DJANGO_PID 2>/dev/null' EXIT
cd frontend && npm run dev -- --host 127.0.0.1
