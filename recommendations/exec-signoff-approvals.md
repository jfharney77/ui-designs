# Exec Sign-off Approvals

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `ExecSignoff.jsx`; the approval gate is enforced server-side.

## Summary
Give Step 3 a real approval record: one or more named approvers, each with a decision, comment, and timestamp. Continue is gated on at least one approval and no rejections, making the sign-off checkpoint enforceable instead of ceremonial.

## Problem
Step 3 (Exec Sign-off) is a placeholder. The step description promises "a named approver signs off before any design investment is made," but nothing captures who approved, when, or with what caveats — and nothing stops a user from continuing without any approval at all.

## Proposed solution
An approvals list on the main page (contracts-list pattern) plus an entry form. Each record captures the approver's name, title, decision, and an optional comment; the timestamp is stamped automatically at entry (`new Date().toISOString()`). The `next` handler blocks Continue from Step 3 unless the list contains at least one `approve` and zero `reject` entries; `needs-changes` entries do not block but are carried forward. On block, a plain red sentence states the unmet condition ("Exec sign-off requires an approval with no rejections.").

## Inputs / Outputs
Captured into main state as `approvals: []`, each entry:
- `approver`: string, required, non-empty.
- `title`: string, required (e.g. "VP, Services Engineering").
- `decision`: enum `"approve" | "reject" | "needs-changes"`, required.
- `comment`: string, optional; required when decision is `reject` or `needs-changes`.
- `decided_at`: ISO 8601 string, set automatically on add, not user-editable.

Outputs:
- `approvals` array in the `intake:submitted` event `detail`.
- Gate state consumed by the existing `next` handler.

## UI
Inside the step card:
- Approval rows in the `.contractBox` style: approver bold 15px with title muted beside it, decision and comment as muted 14px text lines, human-readable date ("3 Jul 2026, 14:02") right-aligned muted, Remove button (white, 1px #0672CB border, blue bold text).
- Entry form: Approver and Title text inputs, Decision `<select>`, Comment textarea, solid #0672CB "Record decision" button. Inputs 1px #D2D2D2, radius 2px, padding 10px 12px, 14px sans.
- Validation and gate failures as plain red #CE1126 sentences. Decisions render as plain words — no colored badges, pills, or icons.

## Implementation notes
- Entry form as child component `ApprovalEntry.dc.html` mounted via `<dc-import name="ApprovalEntry" onadd="{{ addApproval }}"></dc-import>`; the component stamps `decided_at` itself before calling `onadd` so the main page stays a dumb list owner.
- Conditional comment requirement (reject/needs-changes) is the only new validation shape; implement inside the child, not the parent.
- Gate in `next`: `if (step === 3 && !(approvals.some(a => a.decision === "approve") && !approvals.some(a => a.decision === "reject")))` → set `step3Error`, return.
- Date formatting for display happens in `renderVals()` (holes are dotted lookups only). Store ISO, render formatted.
- This is a UI record, not authentication — spec assumes the person at the keyboard is trusted to enter decisions; real identity comes later with a backend.

## Effort
M — one child component with a conditional validation rule, list state, gating, and timestamp handling; structurally a sibling of the Step 4 work.
