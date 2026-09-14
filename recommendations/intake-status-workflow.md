# Intake Status Workflow

- **Status:** next (2 of 5)
- **Depends on:** auth-and-roles
- **Built so far:** backend only: transition graph, role gates, 409/403, audit events, `include_archived`. Missing: the API does not return the legal next transitions, and no UI renders them.

## Summary
Submitted intakes gain a lifecycle beyond "submitted": in-review, approved, rejected, archived. Status changes are role-gated and audited, so an intake's position in the governance process is always visible and attributable.

## Problem
The backend stores every intake as `"submitted"` forever. There is no way to mark that review has started, record the outcome, or retire old records — the dashboard can only show an undifferentiated list.

## Proposed solution
Add a `status` field with a fixed transition graph, enforced server-side:

    submitted  -> in-review | rejected
    in-review  -> approved | rejected
    approved   -> archived
    rejected   -> archived

- `POST /api/intakes/{id}/status` with `{status, comment?}` performs a transition; anything not in the graph returns 409.
- Who may transition: approver or admin for in-review/approved/rejected; archived is admin-only. Submitters cannot change status.
- Every accepted transition appends an audit event `{at, actor, action: "status:<from>-><to>", detail: comment}` to the intake's audit log; `GET /api/intakes/{id}` returns the log.
- New intakes start at `submitted`; the list endpoint returns `status` so the dashboard can filter.

## Inputs / Outputs
- Input: `POST /api/intakes/{id}/status` `{"status": "in-review", "comment": "picked up by platform review"}` with the caller's JWT.
- Output: the updated stored intake; 409 on illegal transition, 403 on role violation.
- Audit event shape: `{at: ISO-8601, actor: username, action: string, detail: string}` — also reused by notifications and reminders.

## UI
Dashboard rows show the status written as plain words in the muted #636363 text style (no pills, no colors-as-meaning). The detail view lists audit events as plain sentences, newest first, and offers the legal next transitions as buttons in the existing styles: primary blue for the forward path (Start review, Approve), white/blue-outline for Reject and Archive. Illegal actions are simply not rendered.

## Implementation notes
- The transition graph lives in one server-side dict; the frontend never decides legality, it only renders what the API says is available.
- Role enforcement reuses auth-and-roles.md's JWT roles; in dev mode (no auth) the actor is recorded as "dev".
- The audit log is an append-only table keyed by intake id — the same table receives notification and reminder events, giving one chronological history per intake.
- Archived intakes stay readable; the list endpoint can exclude them by default with `?include_archived=true` to opt in.

## Effort
S — one column, one endpoint, one dict of transitions, and an append-only audit table.
