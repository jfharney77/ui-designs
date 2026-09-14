# Superseded

This JSON-file backend is no longer used. The wizard's backend is the repo-root
`backend/` (SQLite, port 8500), which accepts the same `POST /api/intakes`
payload, keeps every section of it, and enforces the wizard gates.
`agent-intake/start_backend.sh` starts that service. Its tests are not in
`pytest.ini` any more; the payload round-trip cases were carried over to
`backend/tests/test_intake_backend.py`.

Deleting this directory is listed in `DEFERRED_ACTIONS.md`.
