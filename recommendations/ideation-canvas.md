# Ideation Canvas

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `IdeationCanvas.jsx`.

## Summary
Replace Step 1's placeholder zone with a structured form that captures the raw idea: the problem, the opportunity, and why an agent is the right shape for it. The intake record starts with substance instead of an empty checkpoint the user clicks through.

## Problem
Step 1 (Ideate) renders only the gray placeholder zone ("Content, inputs, and outputs for this step will be mapped out in a later pass"). Nothing entered at the ideation stage is captured, so the intake record contains contracts but no statement of what problem the agents solve or why the effort exists.

## Proposed solution
Swap the `notStep4` placeholder for a dedicated Step 1 block (mirroring how `isStep4` conditionally renders the contracts section in `Agent Intake.dc.html`). The block holds three labeled multi-line fields, saved into main-page state as the user types. Continue from Step 1 stays enabled (ideation is allowed to be rough), but a muted note appears if all fields are empty.

## Inputs / Outputs
Captured into main `Component` state as `ideation`:
- `problem_statement`: string — what hurts today and for whom.
- `opportunity`: string — what improves if solved, order-of-magnitude value.
- `agent_rationale`: string — why an agent (vs. script, dashboard, human process).

Outputs:
- `ideation` object included in the `intake:submitted` event `detail` alongside `contracts`.
- Fields feed later steps (e.g. Assess & Align readers see the same object once persistence lands).

## UI
Inside the existing step card, under the step description:
- Three labeled textareas stacked vertically (labels 14px #161616 above each control; textareas full-width up to 640px, 1px solid #D2D2D2, radius 2px, padding 10px 12px, font-size 14px, 3–4 rows; focus border #0672CB).
- One muted (#636363, 14px) helper sentence under each label where wording needs guidance, e.g. "Who has this problem and how often does it occur?"
- No section heading beyond the existing step title; whitespace separates fields (no divider lines).
- If the user continues with all three empty: a single muted sentence "Ideation fields are empty — you can return to this step later." (informational, not red, not blocking).

## Implementation notes
- State lives in the main page `Component` (`this.state.ideation = { problem_statement: "", opportunity: "", agent_rationale: "" }`), not a child component — the fields are plain controlled textareas with no internal behavior, so a `dc-import` child adds indirection without benefit.
- Expose `onProblemChange`-style handlers via `renderVals()` reading `e.target.value`; template holes are dotted lookups only, so all string assembly happens in `renderVals()`.
- Render gating: change the placeholder `sc-if` from `notStep4` to a computed `showPlaceholder` (true for steps 2, 3, 5 until those specs land) and add `isStep1`.
- Include `ideation` in the `submit` handler's `CustomEvent` detail and reset it in `restart`.
- Spacing: reuse the page's `.gap32` (self-defined) and `gap12`/`gap16` atomics; runtime atomics stop at `gap24`.

## Effort
S — three controlled textareas, one state object, one event-payload addition; no child component, no validation rules.
