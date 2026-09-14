# Agent Intake Service

FastAPI + SQLite backend for the Agent Intake wizard, and the app's only backend.
Implements six specs from `../recommendations/`: intake-backend-api, auth-and-roles,
intake-status-workflow, submission-notifications, intake-pdf-export (server print
view), scheduled-reminders. It also serves the AI routes under `/api/ai/*`
(`ai/`, see [AI.md](AI.md)), which used to be the separate `ai-backend` on port 8600.

## Run

    ./run.sh          # creates .venv, installs deps, serves on http://localhost:8500

Or `../agent-intake/start_all.sh` to start this service together with the React
wizard.

The database is `backend/intakes.db` (override with `INTAKE_DB`).

## Dev mode

`DEV_MODE=1` (the default) keeps the static frontend working with no login:
reads are open, and unauthenticated writes run as a built-in `dev` admin
identity. Set `DEV_MODE=0` to require a Bearer token on every write.

## Seeded users

| username | password | role |
|---|---|---|
| admin | admin123 | admin |
| alice | alice123 | approver |
| bob | bob123 | submitter |

Passwords are salted-sha256 for dev convenience — swap for bcrypt before real use.

## API

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | /api/health | none | liveness + dev_mode flag |
| POST | /api/auth/login | none | {username, password} -> {access_token, role, display_name} |
| GET | /api/auth/me | token (or dev) | current identity |
| GET | /api/intakes | none | list, newest first; limit/offset; `include_archived=true` to opt in |
| GET | /api/intakes/{id} | none | full record incl. contracts + audit events |
| POST | /api/intakes | write | accepts the wizard's `intake:submitted` payload (+ optional title); validates contracts; stores every section (ideation, stakeholders, signoff, pathdecision, comments, extra keys) and returns them on read; enqueues notifications |
| POST | /api/intakes/{id}/status | write, role-gated | {status, comment}; enforces submitted -> in-review/rejected, in-review -> approved/rejected, approved/rejected -> archived (archived: admin only) |
| GET | /api/intakes/{id}/print | none | self-contained print-ready HTML record |
| GET/POST/DELETE | /api/notification-targets[/{id}] | admin | manage email/webhook targets (email is a log stub; webhooks HMAC-signed via `X-Intake-Signature`) |
| POST | /api/notifications/{job_id}/retry | admin | requeue a failed/dead job |
| GET/POST | /api/ai/* | none | chat, contract suggestion, similar search, risk, path recommendation — see [AI.md](AI.md) |

Every status change, reminder, and creation appends an audit event
`{at, actor, action, detail}` returned by the detail endpoint.

## Background tasks

One asyncio loop (started on app startup) delivers due notification jobs every
`NOTIFY_SWEEP_SECONDS` (default 30) with backoff 1m/5m/30m/2h then dead, and runs
the reminder sweep every `REMINDER_SWEEP_SECONDS` (default 300): intakes stuck in
`submitted`/`in-review` longer than `REMINDER_THRESHOLD_HOURS` (default 48) get an
audit event + notification, de-duplicated per threshold window.

## PDF upgrade path

`/api/intakes/{id}/print` returns HTML today. The planned `/api/intakes/{id}/pdf`
renders the same HTML with headless Chromium (`--headless=new --print-to-pdf`)
and returns `application/pdf` as `intake-<id>.pdf` (see printview.py docstring).

## Frontend hook

The wizard's `intake:submitted` CustomEvent detail can be POSTed as-is to
`/api/intakes` — the payload shape matches.
