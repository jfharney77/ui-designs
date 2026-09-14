# Intake Backend API

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `backend/` persists the full wizard payload to SQLite; the wizard POSTs on submit.

## Summary
A small FastAPI service that persists submitted intakes so they survive page reloads and can be reviewed later. The static wizard stays exactly as it is; a thin script posts the `intake:submitted` payload to the API.

## Problem
Submissions currently exist only as a `CustomEvent` and a console line in the submitter's browser. Closing the tab loses the record; nobody else can see what was submitted.

## Proposed solution
Keep the frontend a static `.dc.html` app. Add a listener (in the main page's `componentDidMount` or a small helmet-loaded script) for `intake:submitted` that POSTs `event.detail` to a FastAPI service. The service validates the payload against the contract schema, assigns an id and timestamps, and stores it. SQLite via SQLAlchemy is enough to start; the storage layer stays swappable for Postgres.

- `POST /api/intakes` — create from the event detail; server re-validates contracts (`name`, `description`, `latency_ms > 0`, `ucr` in [0,1]) and rejects with 422 on mismatch.
- `GET /api/intakes` — list, newest first, with paging (`limit`/`offset`).
- `GET /api/intakes/{id}` — full record including contracts.
- CORS restricted to the origin serving the static page.

Failure handling in the frontend: if the POST fails, show a plain red retry line on the confirmation screen; the submission stays available in component state until it succeeds.

## Inputs / Outputs
Input payload (from the event, unchanged):

    {
      "completedAt": "2026-07-03T18:20:00Z",
      "steps": ["Ideate", "Assess & Align", "Exec Sign-off", "Spec Design", "Path Decision"],
      "contracts": [
        {"name": "...", "description": "...", "latency_ms": 800, "ucr": 0.97}
      ]
    }

Stored shape adds `id` (uuid), `created_at`, and `status` (initially `"submitted"`). Responses return the stored shape. Contracts live in a child table keyed by intake id.

## UI
No new screens. Two additions to the existing confirmation card, both in the current styling (Roboto sans, muted #636363 text, red #CE1126 for errors): a plain sentence confirming the record was saved ("Saved as intake 7f3a…"), and on failure a red sentence plus a white/blue-outline Retry button matching `.btnSecondary`.

## Implementation notes
- The `intake:submitted` event is the only integration point; the wizard's logic class does not change beyond adding the listener and the saved/failed state.
- FastAPI + Pydantic model mirroring the contract schema keeps validation in one place; reuse the same model for the dashboard and notification specs.
- Run locally with `uvicorn`; serve the static directory from the same origin (FastAPI `StaticFiles`) to avoid CORS entirely in dev.
- No auth in this spec; see auth-and-roles.md for locking down the endpoints.

## Effort
S — one FastAPI file, one table pair, and a ~20-line frontend listener.
