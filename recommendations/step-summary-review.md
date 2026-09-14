# Step Summary Review

- **Status:** shipped
- **Depends on:** ideation-canvas, stakeholder-alignment-matrix, exec-signoff-approvals
- **Built so far:** review rows at the top of step 5 in `App.jsx`.

## Summary
Step 5 opens with a read-only summary of the entire intake — ideation fields, stakeholder readiness, approval outcome, and the contract list — so the submitter reviews the whole record in one place before choosing a delivery path and submitting. Errors of omission surface at the last human checkpoint instead of after submission.

## Problem
By step 5 the intake spans four steps of accumulated state (ideation object, stakeholder matrix, sign-off approvals, contracts), but none of it is visible on the final step. The submitter decides a delivery path and submits blind, relying on memory of what was entered several screens earlier.

## Proposed solution
Render a summary block inside the step-5 card, above the PathDecision component. It is strictly read-only — no edit affordances — and each section reflects live main-page state, so returning to an earlier step and coming back always shows current values. Empty sections state plainly that nothing was entered (muted text), never hiding a gap.

## Inputs / Outputs
Inputs (read from main `Component` state, no new state):
- `intake_type`: string — chosen intake type, when one was selected.
- `ideation.problem_statement`, `ideation.opportunity`, `ideation.agent_rationale`: strings.
- `stakeholders.readiness`: `{total, aligned, concerns, blockers}`.
- `signoff.approved`: boolean, plus `signoff.approvals.length`.
- `contracts`: array — count and names listed.

Outputs: none beyond display; the summary adds nothing to the `intake:submitted` payload (all summarized data is already in it).

## UI
Inside the step-5 card, above PathDecision:
- A "Review" heading (16px, weight 700), then one labeled line or short block per section: Intake type, Problem, Opportunity, Why an agent, Stakeholders ("4 stakeholders — 3 aligned, 1 concern, 0 blockers"), Exec sign-off ("Approved — 2 decisions recorded" or "Not approved"), Contracts ("2 contracts: Order Triage Agent, Escalation Agent").
- Labels 14px weight 700 #161616; values 14px #636363; long text clamped to a few lines with full text preserved in state.
- Empty values render as muted "Not provided." — no red, no pills, no boxes, no divider lines; whitespace separates sections.

## Implementation notes
- Pure `renderVals()` computation in the main page: build a `summaryRows` array of `{label, value}` strings and render with `sc-for`; no child component (display-only, no behavior).
- Truthiness guards live in `renderVals()` (template holes are dotted lookups only).
- Sits inside the existing `isStep5` conditional block alongside the PathDecision mount; reuse `gap12`/`gap16` atomics (runtime atomics stop at `gap24`).

## Effort
S — one computed array and a small template block; no new state, events, or components.
