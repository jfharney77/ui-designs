# Contract Edit In Place

- **Status:** shipped
- **Depends on:** none
- **Built so far:** Edit on each contract row, edit mode in `ContractManualEntry.jsx`.

## Summary
Let users edit a contract already in the Step 4 list instead of deleting and re-entering it. The list row gains an Edit button that loads the contract into the manual entry form in an edit mode; saving replaces the original entry in place.

## Problem
The contract list currently offers only Remove. Fixing a typo in a description or adjusting a latency value means removing the contract and retyping all four fields, which is slow and loses the list position.

## Proposed solution
Reuse ContractManualEntry rather than building a second form. The component gains two optional lowercase props: `initial` (a contract object to prefill) and `onsave` (called instead of `onadd` when present). The main page tracks `editingIndex` (null when adding). Clicking Edit on row i sets `editingIndex: i`, forces `entryMode: "manual"`, and mounts ContractManualEntry with `initial` set to that contract; the button label becomes "Save changes" and a secondary "Cancel" button appears. Save validates with the existing rules, then the main page replaces `contracts[i]` and clears `editingIndex`; Cancel just clears it. While editing, the row being edited shows its Edit button disabled to prevent double entry.

Remounting with different `initial` values needs care: the main page should key the mount off `editingIndex` (or pass `initial` and have the component copy props to state in `componentDidMount` and when a `resetkey` prop changes) so stale field state never leaks between edits.

## Inputs / Outputs
- Input: existing contract `{name, description, latency_ms, ucr}` via the `initial` prop; user edits via the existing four fields.
- Output: validated contract object via `onsave(contract)`; the main page writes it back to `state.contracts[editingIndex]` (order preserved). `intake:submitted` payload shape is unchanged.
- New main-page state: `editingIndex: number | null`.

## UI
Each contractBox row gets an Edit button (white, 1px #0672CB border, blue bold 13px text, 2px radius — same btnSecondary btnSmall style as Remove) placed before Remove in a flex row with gap. In edit mode the form area shows a plain 14px #161616 line "Editing: <name>" above the fields, the primary button reads "Save changes" (#0672CB solid), and Cancel is a secondary button beside it. No highlight on the row being edited beyond the disabled Edit button; no icons, pills, or divider lines.

## Implementation notes
- ContractManualEntry changes: read `this.props.initial` (copy into state on mount / reset-key change), branch the submit handler on `this.props.onsave ?? this.props.onadd`, expose `isEdit` to the template for button labels and the Cancel `<sc-if>` (Cancel calls a lowercase `oncancel` prop).
- All prop names lowercase (`initial`, `onsave`, `oncancel`, `resetkey`) — HTML attributes lose case through dc-import.
- Main page: `contractRows` gains an `edit` handler per row and an `editDisabled` flag; the manual-mode `<sc-if>` passes the new props only while `editingIndex` is non-null.
- Validation logic is untouched — same rules run on save as on add.
- Template holes stay dotted lookups; all branching (labels, which callback) computed in renderVals.
- dc-import children require HTTP serving, not file://; gap atomics stop at gap24.

## Effort
M — touches both the main page state flow and the component's prop handling; the remount/reset behavior is the fiddly part.
