# Intake Dashboard

- **Status:** next (4 of 5)
- **Depends on:** auth-and-roles, intake-status-workflow
- **Built so far:** nothing in React; a `.dc.html` prototype exists in `agent-intake/design_reference/Intake Dashboard.dc.html`. The list and detail endpoints exist.

## Summary
A read-only page listing every submitted intake with its status, progress, and contract count, with drill-down into the full record. Gives approvers and admins one place to see what's in the pipeline.

## Problem
Submitted intakes are invisible. Even with persistence (intake-backend-api.md), there is no way to browse records, check what's awaiting sign-off, or inspect a past intake's contracts.

## Proposed solution
A new static page, `Intake Dashboard.dc.html`, in the same directory and visual system as the wizard. On load it fetches `GET /api/intakes` and renders a list; selecting a row fetches `GET /api/intakes/{id}` and shows the detail beneath the list (single-page, no routing). Read-only in this spec — actions like sign-off stay in the wizard/auth specs.

List columns: submitted date, first contract name (or "—"), contract count, status ("submitted", "approved", "returned"), submitter (when auth exists). Newest first, paged with a plain "Load more" secondary button. A signed-out visitor sees the page shell and a sentence asking them to sign in (once auth lands); until then the endpoint is open, matching the API spec.

Detail view: the intake's timestamps, status written as a sentence, and each agent contract in the same flat bordered box used by the wizard's step 4 (name bold, description muted, guarantees as a plain meta line).

## Inputs / Outputs
- Reads: `GET /api/intakes?limit=25&offset=N` → array of {id, created_at, status, contract_count, first_contract_name, submitted_by}; `GET /api/intakes/{id}` → full record with contracts.
- No writes. Fetch failures render one red #CE1126 sentence with a Retry secondary button.
- Empty state: a muted sentence, "No intakes submitted yet."

## UI
Same chrome as the wizard: white nav with the Dell logo image and links, white band with a 40px Roboto Light page title ("Submitted intakes"), gray #F5F6F7 page background, content in flat white cards with #D2D2D2 1px borders and 4px radii. Rows are white boxes (2px radius) in a vertical list — not a ruled table — with plain text fields; the selected row gets the blue #0672CB border treatment used by active step boxes. No status pills: status is plain text. No icons, numbering, divider lines, serif fonts, or highlighted text.

## Implementation notes
- New `.dc.html` alongside the wizard, sharing `./support.js` and `./delllogo.png`; a plain text link ("View submitted intakes") can sit in the wizard header nav area.
- Data loads in `componentDidMount` with `fetch`; list, selection, and error live in component state; `renderVals` exposes precomputed row objects (template holes are dotted lookups only).
- Remember the runtime's gap atomics stop at 24px — define larger gaps in the helmet style block.
- `dc-import` fetches fail over `file://`; document that the page needs `python3 -m http.server` locally like step 4 does.

## Effort
M — one new page with list/detail state against two existing endpoints; no new backend work.
