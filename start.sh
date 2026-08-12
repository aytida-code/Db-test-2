#!/usr/bin/env bash
set -euo pipefail
PORT=${PORT:-41141}
export PORT
export PYTHONUNBUFFERED=1
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
. .venv/bin/activate
python -m ensurepip --upgrade >/dev/null 2>&1 || true
python -m pip install -r requirements.txt -q
exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --reload
