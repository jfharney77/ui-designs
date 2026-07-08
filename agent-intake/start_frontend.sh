#!/usr/bin/env bash
# Start the React (Vite) dev server on port 5173.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT/frontend"

if [ ! -d node_modules ]; then
  echo "Installing frontend dependencies..."
  npm install
fi

mkdir -p "$ROOT/logs"

echo "Starting frontend on http://localhost:5173 ..."
npm run dev > "$ROOT/logs/frontend.log" 2>&1 &
echo $! > "$ROOT/logs/frontend.pid"
echo "Frontend PID $(cat "$ROOT/logs/frontend.pid") — logs at logs/frontend.log"
