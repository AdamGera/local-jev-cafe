#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec "${COFFEE_PYTHON:-.venv/bin/python}" -m uvicorn server:app \
  --host "${COFFEE_HOST:-127.0.0.1}" --port "${PORT:-8765}" --workers 1
