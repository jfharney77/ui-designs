#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
# Cheap when already satisfied; picks up deps added since the venv was made.
./.venv/bin/pip install -q -r requirements.txt
exec ./.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8500
