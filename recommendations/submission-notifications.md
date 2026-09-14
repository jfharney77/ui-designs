# Submission Notifications

- **Status:** later
- **Depends on:** intake-backend-api, auth-and-roles
- **Built so far:** backend only: targets, job queue with backoff, HMAC webhooks, log-only email. Missing: the admin UI.

## Summary
When an intake is submitted, stakeholders get notified automatically — email for people, webhooks for systems — with the intake summary and its agent contracts. Nobody has to poll the dashboard to learn a proposal is waiting.

## Problem
Submission is a dead end today: the event fires in the submitter's browser and nothing downstream hears about it. Approvers and platform owners find out only if someone tells them.

## Proposed solution
Notifications are a backend concern, driven by the persisted record (intake-backend-api.md), never by the browser. When `POST /api/intakes` commits, the API enqueues one notification job per configured target. A worker sends:

- Email: subject "New agent intake: <first contract name> (+N more)", body with submitter, timestamp, per-contract lines (name, description, latency guarantee, UCR guarantee), and a link to the intake detail page.
- Webhook: POST of the full stored intake JSON to each registered URL, signed with an HMAC header.

Delivery is at-least-once with retry: exponential backoff (1m, 5m, 30m, 2h, give up), attempts recorded per job. A dead-letter state marks targets that exhausted retries so an admin can requeue.

## Inputs / Outputs
- Trigger: successful intake creation (server-side), not the frontend event.
- Config table `notification_targets`: id, kind ("email" | "webhook"), address (email or URL), secret (webhooks), active.
- Jobs table: id, intake_id, target_id, state ("pending" | "sent" | "failed" | "dead"), attempts, last_error, next_attempt_at.
- Webhook payload: the stored intake shape plus `event: "intake.submitted"` and `sent_at`; header `X-Intake-Signature: hex(hmac_sha256(secret, body))`.
- Admin endpoints: CRUD on targets, `POST /api/notifications/{job_id}/retry`.

## UI
One admin-only "Notification targets" section (could live on the dashboard page): a flat white card listing targets with kind, address, and active state as plain text columns, Add/Remove using the existing button styles, and failed jobs shown as red #CE1126 sentences with a Retry button. Standard Dell styling throughout — Roboto sans, #D2D2D2 borders, no pills or icons; state is written out as words ("sent", "failed").

## Implementation notes
- Start with FastAPI `BackgroundTasks` plus a `next_attempt_at` sweep on an interval; move to a real queue only if volume demands it.
- Email via SMTP env config (host, port, from); keep the body plain text first, HTML later.
- Never include secrets in payloads; webhook receivers verify the HMAC.
- Idempotency: include `intake_id` and `job_id` in webhook payloads so receivers can dedupe redeliveries.

## Effort
M — two tables, a worker loop with backoff, and a small admin surface; email/webhook senders themselves are simple.
