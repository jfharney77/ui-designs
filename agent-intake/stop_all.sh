#!/usr/bin/env bash
# Stop the backend and frontend started by the start_*.sh scripts.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

stop_pid() {
  local name="$1" pidfile="$2"
  if [ -f "$pidfile" ]; then
    local pid
    pid="$(cat "$pidfile")"
    if kill -0 "$pid" 2>/dev/null; then
      echo "Stopping $name (PID $pid)..."
      # Kill the process group so child workers (uvicorn reloader, vite) also die.
      kill "$pid" 2>/dev/null || true
      pkill -P "$pid" 2>/dev/null || true
    fi
    rm -f "$pidfile"
  else
    echo "No $name PID file found."
  fi
}

stop_pid "backend" "$ROOT/logs/backend.pid"
stop_pid "frontend" "$ROOT/logs/frontend.pid"

# Fallback: free the ports in case PIDs drifted.
for port in 8500 5173; do
  pid="$(lsof -ti tcp:"$port" 2>/dev/null || true)"
  if [ -n "$pid" ]; then
    echo "Freeing port $port (PID $pid)..."
    kill $pid 2>/dev/null || true
  fi
done

echo "Done."
