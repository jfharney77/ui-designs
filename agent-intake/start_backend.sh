#!/usr/bin/env bash
# Start the FastAPI backend on port 8500.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT/backend"

VENV="$ROOT/backend/.venv"
if [ ! -d "$VENV" ]; then
  echo "Creating Python virtualenv..."
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install --upgrade pip >/dev/null
  "$VENV/bin/pip" install -r requirements.txt
fi

mkdir -p "$ROOT/backend/data" "$ROOT/logs"

echo "Starting backend on http://localhost:8500 ..."
"$VENV/bin/uvicorn" main:app --host 0.0.0.0 --port 8500 --reload \
  > "$ROOT/logs/backend.log" 2>&1 &
echo $! > "$ROOT/logs/backend.pid"
echo "Backend PID $(cat "$ROOT/logs/backend.pid") — logs at logs/backend.log"
