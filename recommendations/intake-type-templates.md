# Intake Type Templates

- **Status:** shipped
- **Depends on:** ideation-canvas
- **Built so far:** type select and drafts in `App.jsx`; `intake_type` in the payload.

## Summary
Step 1 offers a "Start from an intake type" select with a few common agent archetypes (customer-support, internal-tooling, data-processing). Choosing one prefills the ideation fields with a starting draft the user edits freely, and the chosen type is recorded in the intake record for downstream reporting.

## Problem
Every intake starts from three empty ideation fields, though most proposals fall into a handful of recurring shapes. Submitters retype the same framing, and the record never captures which category an intake belongs to, so reporting can't segment by intake type.

## Proposed solution
A Dell-styled select above the IdeationCanvas mount on step 1, placeholder option first ("Start from an intake type"). Selecting a type overwrites the ideation object with that template's draft text (problem statement, opportunity, agent rationale) and stores the type key in main-page state. The user edits the prefilled text like any typed text; switching types overwrites again (prefill is a deliberate action, same rule as the contract templates library). The type rides in the submit payload as `intake_type`.

## Inputs / Outputs
Inputs: selection from a static in-page template table:
- `customer-support` — Customer-support agent: triage/deflection framing.
- `internal-tooling` — Internal-tooling agent: employee workflow automation framing.
- `data-processing` — Data-processing agent: pipeline enrichment/validation framing.

Outputs:
- `intake_type`: string key ("" when never chosen) in main state and in the `intake:submitted` payload.
- `ideation` object prefilled via the same state path the IdeationCanvas `onchange` writes.

## UI
On step 1, above the ideation fields:
- Label "Start from an intake type" (14px #161616) over a select (1px #D2D2D2 border, radius 2px, padding 10px 12px, font-size 14px, white background) with the placeholder option first and one option per type.
- One muted (#636363, 14px) sentence under it: "Selecting a type replaces the fields below with a starting draft."
- No pills, boxes, or divider lines; whitespace separates it from the canvas.

## Implementation notes
- Main-page state only: `intake_type` string plus the existing `ideation` object; the select is controlled (`value` + `onChange` reading `e.target.value` in `renderVals()`).
- Prefill re-seeds the mounted IdeationCanvas by changing its `value` prop; since the canvas reads `value` at mount, re-key the mount (conditional re-render via a changing key/resetkey pattern) or accept mount-time seeding — implementation should force a re-seed on type change.
- Include `intake_type` in the submit payload and clear it in `restart`.
- Template drafts are plain strings in the logic class — no fetch, no backend dependency.

## Effort
S — a controlled select, a static template table, one state key, one payload addition; the only subtlety is re-seeding the mounted canvas.
