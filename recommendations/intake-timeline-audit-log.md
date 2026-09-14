# Intake Timeline Audit Log

- **Status:** next (5 of 5)
- **Depends on:** intake-dashboard, intake-status-workflow
- **Built so far:** backend only: `audit_events` table, returned by `GET /api/intakes/{id}`. Missing: the timeline in the dashboard detail view.

## Summary
A chronological audit trail on each submitted intake: who did what, when — submission, status changes, approvals, edits. Shown as a plain time-ordered list inside the dashboard's detail view so reviewers can reconstruct an intake's history.

## Problem
An intake record captures only its final state. Once sign-off actions, edits, or status changes exist (auth-and-roles.md), there is no record of the sequence of events, which approvers and admins need for accountability.

## Proposed solution
The backend appends audit events to each intake; the frontend renders them read-only. `GET /api/intakes/{id}` returns the record plus an `audit` array of events, newest last. The dashboard's detail view (intake-dashboard.md) renders the list under the contracts: one row per event with the timestamp, actor, action, and optional detail as plain text — no icons, no connector lines, no colored dots.

Event actions in v1: `submitted`, `status_changed`, `approved`, `returned`, `edited`. Events are append-only; nothing in the UI mutates them.

## Inputs / Outputs
- Reads: `GET /api/intakes/{id}` → adds `audit: [{at: ISO timestamp, actor: string, action: string, detail: string|null}]`.
- Writes: none from this UI. The backend writes events as a side effect of its own endpoints (POST intake → `submitted`; approval endpoints → `approved`/`returned`; etc.).
- Empty state: a single muted sentence, "No activity recorded." (only possible for records predating the feature).

## UI
Rendered inside the existing detail card on the dashboard: a bold 16px "Activity" label, then one line per event — timestamp in muted #636363, then actor and action in #161616, detail sentence in muted text beneath when present. Rows separated by whitespace only (no rules). Timestamps formatted as plain local date-time text.

## Implementation notes
- Frontend: an `<sc-for>` over precomputed event row objects in `renderVals` (formatted timestamp string, combined actor+action sentence). No component state beyond the fetched record.
- Backend (intake-backend-api.md): an `audit_events` table keyed by intake id with (at, actor, action, detail); actor comes from the JWT once auth-and-roles.md lands, "system" before that.
- Ordering guaranteed by the backend (ORDER BY at ASC); the frontend renders as received.
- Until the backend exists, sample data includes plausible audit arrays so the UI is demonstrable offline.

## Effort
S — a read-only list in an existing detail view plus one backend table written by existing endpoints.
