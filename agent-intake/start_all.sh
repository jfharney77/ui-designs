#!/usr/bin/env bash
# Start both the backend (8500) and frontend (5173).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

bash "$ROOT/start_backend.sh"
bash "$ROOT/start_frontend.sh"

echo ""
echo "Agent Intake is starting up:"
echo "  Backend:  http://localhost:8500  (docs at /docs)"
echo "  Frontend: http://localhost:5173"
echo ""
echo "Run ./stop_all.sh to stop both."
