# Intake Review Comments

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `CommentsPanel.jsx`; comments are in the payload and stored.

## Summary
Let reviewers attach short comments to any wizard step — who said it, what they said, when. The intake record carries the conversation that shaped it, not just the final field values.

## Problem
Feedback on an intake currently happens outside the tool (chat, email) and is lost. When an approver at Exec Sign-off asks "was the latency guarantee challenged?", there is no in-record trail; the wizard stores outcomes but none of the review dialogue.

## Proposed solution
A comments panel available on every step, rendered below the step's content inside the existing step card. Each comment records an author name, free text, and an automatic timestamp. Comments are grouped per step and stored in main-page state keyed by step, so navigating Back and forward preserves them.

## Inputs / Outputs
Captured into main state as `comments: { [stepTitle]: [] }`, each entry:
- `author`: string, required, non-empty.
- `text`: string, required, non-empty.
- `created_at`: string — ISO 8601, set automatically at add time.

Outputs:
- The full `comments` object included in the `intake:submitted` event `detail` alongside `contracts`.
- Per-step comment counts available for later surfaces (e.g. the intake dashboard spec).

## UI
Inside the step card, below the step's own content:
- A plain 16px weight-700 "Comments" heading with the step name in the same line, e.g. "Comments — Ideate" (single heading, no divider line above it).
- Existing comments as stacked rows: author bold 14px #161616, timestamp muted 13px #636363 beside it, comment text 14px below; whitespace separates rows.
- Add form: "Your name" text input and a comment textarea (both 1px #D2D2D2, radius 2px, padding 10px 12px, font-size 14px, focus border #0672CB), then a solid #0672CB "Add comment" button.
- Validation failures (missing name or text) as plain red #CE1126 sentence lines. No pills, icons, or divider lines.

## Implementation notes
- Implement as a reusable child component `CommentsPanel.dc.html` mounted per step via `<dc-import name="CommentsPanel" label="{{ stepTitle }}" comments="{{ stepComments }}" onadd="{{ addComment }}"></dc-import>` — lowercase prop names (HTML attributes lose case), standalone console.info fallback like the contract components.
- `created_at` is set inside the component with `new Date().toISOString()`; the parent stores what `onadd` delivers verbatim.
- Timestamps display via `toLocaleString()` computed in `renderVals()` (template holes are dotted lookups only).
- `dc-import` children do not load over `file://`; test via `python3 -m http.server`.

## Effort
S — one small child component plus a keyed-object addition to main-page state and the submit payload.
