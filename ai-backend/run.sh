#!/usr/bin/env bash
# ai-backend was merged into backend/ (routes under /api/ai/* on port 8500).
echo "ai-backend no longer runs on its own: its endpoints are served by backend/ on port 8500." >&2
echo "Start it with: backend/run.sh   (or agent-intake/start_all.sh)" >&2
exit 1
