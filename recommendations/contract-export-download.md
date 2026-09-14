# Contract Export Download

- **Status:** later
- **Depends on:** none
- **Built so far:** Step 4 contract download (`ContractExport.jsx`). Missing: full-record export from the confirmation screen.

## Summary
One-click export of the defined agent contracts as a .json file from Step 4, and export of the full intake record from the confirmation screen after submit. Exports round-trip through the existing JSON import, so contracts can be saved, shared, and reloaded into another intake.

## Problem
Contracts exist only in page state. A refresh loses them, there is no way to hand a drafted contract set to a colleague, and after submit the intake record lives solely in a fired DOM event that nothing may have captured.

## Proposed solution
Two export points, both producing downloads via a Blob + temporary object URL + programmatic anchor click (no server).
1. Step 4: an "Export contracts" secondary button beside the mode buttons, enabled only when at least one contract exists. Downloads `agent-contracts.json` containing exactly the array shape ContractJsonImport accepts, so import⇄export is symmetric.
2. Confirmation screen: a "Download intake record" secondary button next to Start a new intake. Downloads `intake-record.json` containing the same object as the `intake:submitted` event detail: `{completedAt, steps, contracts}`.

Filenames include a date suffix (e.g. `agent-contracts-2026-07-03.json`) so repeated exports don't collide. If the schema-versioning spec lands, exports switch to the versioned wrapper `{"schema_version": N, "contracts": [...]}`; import already accepts both forms.

## Inputs / Outputs
- Input: current `state.contracts` (Step 4) or the assembled submit detail (confirmation screen); no user-entered data.
- Output: downloaded files — `agent-contracts-<date>.json` (array of `{name, description, latency_ms, ucr}`, pretty-printed 2-space) and `intake-record-<date>.json` (`{completedAt, steps, contracts}`).
- To export after submit, the main page stores the detail object in state (`submittedRecord`) at submit time instead of only passing it to the event.

## UI
Both buttons use the existing btnSecondary style: white, 1px #0672CB border, blue bold 14px text, 2px radius, hover #EBF5FC. Step 4's button sits in the same flex row as Enter manually / Import JSON, right-aligned via margin-left auto so entry modes and export stay one row. Disabled state (no contracts): #D2D2D2 border, #636363 text, no pointer. No icons, pills, or divider lines; no confirmation toast — the browser's own download UI is the feedback.

## Implementation notes
- Export helper lives in the main page's logic class (it owns `contracts`): build `JSON.stringify(data, null, 2)`, `new Blob([s], {type: "application/json"})`, `URL.createObjectURL`, click a created `<a download=...>`, then `URL.revokeObjectURL`. No component changes required.
- Add `hasContracts`/`exportContracts`/`downloadRecord` to renderVals; buttons bind via template holes as usual (no expressions in holes).
- `submittedRecord` joins main-page state; restart clears it alongside contracts.
- Blob downloads work over both HTTP and file://, but Step 4 itself still needs HTTP for its dc-import children.
- Keep the exported array field order matching the schema docs (name, description, latency_ms, ucr) for human diffability.

## Effort
S — main-page-only change with a small, well-known download pattern; the only design decision is the export envelope shape.
