# Contract Templates Library

- **Status:** shipped
- **Depends on:** none
- **Built so far:** template select in `ContractManualEntry.jsx`.

## Summary
A library of predefined contract templates for common agent archetypes (triage, summarization, retrieval, escalation, monitoring) that prefill the manual entry form with sensible defaults. Users start from a vetted baseline instead of a blank form, which speeds up entry and nudges guarantees toward realistic values.

## Problem
Every contract today starts from four empty fields in ContractManualEntry. Users who don't know typical latency or UCR values for a class of agent either guess or leave the step to research, and similar agents get inconsistent guarantees across intakes.

## Proposed solution
Add a template picker above the form in ContractManualEntry. Selecting a template writes its values into the component's existing `name`, `description`, `latency`, and `ucr` state; the user then edits any field and clicks the existing Add contract button. Templates are data, not behavior: validation and `onadd` are unchanged. Selecting "Start from blank" clears the form. Prefilled values are ordinary field state, so switching templates after editing overwrites edits (acceptable; the form is short).

Initial template set (hardcoded in the component):
- Triage agent — routes inbound items to queues. latency_ms 800, ucr 0.95
- Summarization agent — condenses documents/threads. latency_ms 3000, ucr 0.90
- Retrieval agent — answers from a knowledge base. latency_ms 1500, ucr 0.92
- Escalation agent — detects and hands off to humans. latency_ms 500, ucr 0.99
- Monitoring agent — watches streams, raises alerts. latency_ms 1000, ucr 0.97

## Inputs / Outputs
- Input: template choice (select element; value is a template id string).
- Output: unchanged contract object `{name, description, latency_ms, ucr}` passed to `onadd`; templates never bypass validation.
- State: `templates` array lives as a constant in ContractManualEntry's constructor; no main-page state changes, nothing new in the `intake:submitted` event.

## UI
A labeled `<select>` ("Start from a template") at the top of the existing form column, styled like current inputs: white background, 1px #D2D2D2 border, 2px radius, 14px Roboto, focus border #0672CB. First option "Start from blank". Below the select, a single muted #636363 13px line showing the selected template's description so users see what they picked before editing. No pills, no icons, no divider lines; spacing separates the picker from the Name field.

## Implementation notes
- Change is contained to ContractManualEntry.dc.html; the main page and `onadd` contract are untouched.
- Template list is a constructor constant; `renderVals()` exposes `templateOptions` (id + label) for an `<sc-for>` over `<option>` elements and an `onTemplate` change handler that looks up the id and calls `setState` with the four field values.
- `<select>` value binding follows the same controlled pattern as the existing inputs (`value="{{ selectedTemplate }}"`, handler reads `e.target.value`).
- Keep `button,input,select,textarea{font-family:inherit}` so the select stays sans.
- Uses existing gap atomics (gap4/gap16); nothing larger than gap24 needed.
- Works over file:// for standalone preview of the component itself, but the parent page still needs HTTP for dc-import.

## Effort
S — one component file, static data, no schema or state-flow changes.
