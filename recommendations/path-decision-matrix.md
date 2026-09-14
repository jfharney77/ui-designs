# Path Decision Matrix

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `PathDecision.jsx`; the justification gate is enforced server-side.

## Summary
Build out Step 5 (Path Decision) as a small decision matrix: score the candidate delivery paths against fixed criteria, then record a final path choice with a written justification. Submit is gated on a recorded decision, so every completed intake ends with an explicit, explained commitment.

## Problem
Step 5 is a placeholder, yet it is the last checkpoint before Submit. The step description says "decide the delivery path," but the page neither presents options nor records which path was chosen or why — the `intake:submitted` event currently carries contracts and nothing about the decision the step exists for.

## Proposed solution
A two-part Step 5 block on the main page. Part one: a scoring grid with one row per path — `build`, `buy`, `extend`, `pilot` — and three fixed criteria columns (cost, time-to-value, risk), each scored 1–5 via a `<select>`; a computed total renders per row. Part two: a final decision — a `<select>` of the four paths (pre-selecting the highest-scoring row as a suggestion, never auto-committing) and a required justification textarea. The Submit intake button's handler blocks until a path is selected and the justification is non-empty, showing a plain red sentence otherwise.

## Inputs / Outputs
Captured into main state as `pathDecision`:
- `scores`: object keyed by path (`build|buy|extend|pilot`), each `{ cost: 1-5, time_to_value: 1-5, risk: 1-5 }` (risk scored so higher = better, i.e. lower risk).
- `chosen_path`: enum `"build" | "buy" | "extend" | "pilot"`, required before submit.
- `justification`: string, required before submit.

Outputs:
- `pathDecision` (scores, chosen path, justification) added to the `intake:submitted` event `detail` alongside `contracts`.
- Row totals are derived in `renderVals()`, not stored.

## UI
Inside the step card:
- Scoring grid as a CSS grid (path label column + three criteria columns + total column). Column headers plain bold 14px #161616; rows separated by whitespace only — no rules or zebra striping. Score controls are compact selects (1px #D2D2D2, radius 2px). Total renders as plain 14px text.
- Below the grid: "Delivery path" `<select>` and "Justification" textarea with labels above (14px #161616), inputs full-width to 640px, focus border #0672CB.
- Suggestion appears as one muted #636363 sentence ("Highest score: extend.") — plain text, no highlight.
- Gate failure: plain red #CE1126 sentence above the Submit button.

## Implementation notes
- Keep everything in the main page `Component`; the grid is repetitive but static-shaped, so `sc-for` over a `pathRows` array from `renderVals()` (each row carrying per-cell values and onChange handlers) beats a child component — there is no reuse case.
- Template holes are dotted lookups only: totals, the suggestion sentence, and select `value` bindings are all computed in `renderVals()`.
- Extend the existing `submit` handler with the gate (mirror the Step 4 `next` gate: set `step5Error`, return) and add `pathDecision` to the CustomEvent detail; reset in `restart`.
- Grid uses `display:grid` with `gap` (own class if >24px; runtime atomics stop at gap24).
- 4 paths × 3 criteria = 12 selects; keep state as one nested object and update immutably via spread in each handler.

## Effort
M — no child component, but 12 bound controls, derived totals, gating, and event-payload changes make it the largest single-step build after contracts.
