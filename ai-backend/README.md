# ai-backend (merged)

This service was merged into the intake service. Its code now lives in
`backend/ai/`, its routes are served under `/api/ai/*` on port 8500, its tests
are `backend/tests/test_ai.py`, and its docs are `backend/AI.md`.

What is left here is not used: `requirements.txt`, the old `tests/conftest.py`,
and your untracked `.env` / `.venv`. `backend/main.py` still reads
`ai-backend/.env` if it exists, so your provider settings keep working until you
move them to `backend/.env`. Removing this directory is listed in
`DEFERRED_ACTIONS.md`.
