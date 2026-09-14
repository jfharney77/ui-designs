# Scheduled Reminders

- **Status:** shipped
- **Depends on:** submission-notifications, intake-status-workflow
- **Built so far:** `backend/reminders.py` sweep with audit events and notifications.

## Summary
A background task nudges approvers and stakeholders when an intake sits in the same status too long. Proposals stop silently stalling between submission and executive sign-off.

## Problem
Nothing follows up. An intake submitted on Friday can sit in "submitted" indefinitely; approvers only act if they happen to look, and submitters have no signal that their proposal is stuck rather than rejected.

## Proposed solution
A periodic sweep (asyncio task in the existing FastAPI service, no external scheduler) runs every few minutes and finds intakes whose status is non-terminal (`submitted`, `in-review`) and whose last status change is older than a configurable threshold. For each stale intake it:

- Emits a reminder through the existing notification machinery (submission-notifications.md): email stub to approver targets, webhook where configured.
- Appends an audit event `{at, actor: "system", action: "reminder", detail: "in 'submitted' for 49h"}` so reminders are visible in the intake's history.
- Records the reminder time so the same intake is not re-nudged until a full threshold passes again (no reminder storms).

Thresholds are environment-configured: `REMINDER_THRESHOLD_HOURS` (default 48) and `REMINDER_SWEEP_SECONDS` (default 300). Terminal statuses (`approved`, `rejected`, `archived`) are never reminded.

## Inputs / Outputs
- Input: the intakes table (status + last status-change time from the audit log) and the notification targets config.
- Output: reminder notifications per stale intake, plus one audit event per reminder. No new endpoints; the behavior is observable via the audit log and service logs.
- Config: `REMINDER_THRESHOLD_HOURS`, `REMINDER_SWEEP_SECONDS`.

## UI
None of its own. Reminder events appear in the dashboard detail view's audit history as plain sentences in the standard muted text style ("Reminder sent — in 'submitted' for 49 hours"), consistent with the no-pills, no-icons rules.

## Implementation notes
- The sweep derives "time in status" from the newest `status:*` audit event (or `created_at` for never-transitioned intakes) — no extra column to keep in sync.
- Reminder de-duplication also reads the audit log: skip if the newest `reminder` event is younger than the threshold.
- Keep the task crash-safe: wrap each sweep in try/except and log failures; a failed sweep must not kill the service loop.
- If the service later scales to multiple workers, move the sweep behind a lock or a real scheduler; single-process asyncio is fine now.

## Effort
S — one asyncio loop, one query over existing tables, reuse of the notification sender.
