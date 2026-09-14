# Accessibility ARIA Pass

- **Status:** shipped
- **Depends on:** none
- **Built so far:** stepper list with `aria-current`, `role="alert"` errors, labelled controls in `App.jsx`.

## Summary
A page-level accessibility pass on the intake wizard: the stepper becomes a navigable list with the current step announced, errors are announced as alerts, and ambiguous controls get accessible names. Screen-reader users can follow where they are in the flow and why a Continue was refused.

## Problem
The wizard's structure is visual-only. The stepper is anonymous divs, so assistive tech reads five unlabeled fragments with no indication of the active step; the gate-error line renders silently; per-contract Edit/Remove buttons all announce identically; the intake-type select has a visible caption but no programmatic label.

## Proposed solution
Page-level attributes only, all either static or computed in `renderVals()` (the DC runtime resolves attribute holes):
- Stepper row: `role="list"`; each step box `role="listitem"` with `aria-current` = `"step"` on the active step and `"false"` otherwise.
- Gate-error line: `role="alert"` so gating failures are announced when they appear.
- Contract rows: Edit and Remove buttons get `aria-label` including the contract name ("Edit contract Order Triage Agent").
- Intake-type select: `aria-label` matching its visible caption.
- Banner logo `img` keeps its verified `alt="Dell Technologies"`.

## Inputs / Outputs
None at runtime — attributes only; no state or payload changes.

## UI
No visual change whatsoever.

## Implementation notes
- Only attributes expressible in the DC template are used: static strings or `{{ hole }}` values computed per row in `renderVals()` (e.g. `aria-current`, per-contract labels). Nothing requiring imperative DOM mutation.
- `aria-current="false"` is valid and preferable here to conditionally omitting the attribute, which the template syntax can't express.
- Child components (form inputs inside IdeationCanvas, StakeholderMatrix, ExecSignoff, PathDecision, the contract components, CommentsPanel) each need their own label/announcement pass — **follow-up work**, out of this spec's scope since those files are separately owned.
- Keyboard operability of the page itself is covered by native controls plus the wizard-keyboard-navigation spec.

## Effort
S — attribute-only changes in one file.
