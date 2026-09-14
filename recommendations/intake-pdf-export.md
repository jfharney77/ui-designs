# Intake PDF Export

- **Status:** later
- **Depends on:** intake-backend-api, auth-and-roles
- **Built so far:** print stylesheet (`noPrint`, `@media print`) and server HTML at `/api/intakes/{id}/print`. Missing: a print button and the PDF endpoint.

## Summary
A printable, archivable record of a submitted intake — the five checkpoints, the agent contracts, and the submission metadata — produced first via a print stylesheet, later via server-side rendering. Gives sign-off a document trail.

## Problem
An approved intake has no artifact. There is nothing to attach to an email, file with governance records, or hand to an exec who wants to review offline.

## Proposed solution
Two phases sharing one layout.

Phase 1 (client, no backend): a "Print record" secondary button on the confirmation screen and the dashboard detail view. It reveals a print-only section of the page — structured summary of the intake — and calls `window.print()`. An `@media print` stylesheet hides the app chrome (nav, stepper, buttons) and formats the record for A4/Letter: 12pt minimum Roboto text, black on white, contracts as sequential blocks with page-break-inside avoided.

Phase 2 (server): `GET /api/intakes/{id}/pdf` renders the same layout as a standalone HTML template and converts it with headless Chromium on the server, returning `application/pdf` with a stable filename (`intake-<id>.pdf`). The notification emails (submission-notifications.md) can then attach or link the PDF.

## Inputs / Outputs
- Input: the stored intake record — id, created_at, status, submitted_by (when auth exists), steps, contracts.
- Phase 1 output: the browser's print/PDF dialog output; no data leaves the page.
- Phase 2 output: `GET /api/intakes/{id}/pdf` → PDF bytes; cache by intake id + updated_at since records are effectively immutable after approval.
- Document contents: title ("Agent intake record"), submission date and id, the five step names with their descriptions, then each contract: name, description, latency guarantee in ms, UCR guarantee.

## UI
On screen, only one new control: a "Print record" white/blue-outline button next to "Start a new intake" on the confirmation card, and in the dashboard detail view. The printed page follows the same rules as the app: Roboto (falling back to Helvetica/Arial), no serif fonts, no decorative rules or numbering — structure comes from spacing and bold weights; contracts render as bordered boxes matching the on-screen contract style. Header carries the Dell logo image at print resolution.

## Implementation notes
- Keep one source of truth for the record layout: a template fragment used by both the print section and the server template, so the two phases can't drift.
- Print CSS gotchas: set `color-adjust: exact` where borders matter, avoid `100vh` layouts in the print section, and test both A4 and Letter.
- Phase 2 uses the same headless Chrome approach already used to verify this project's pages; run it in the API container with a pool of one — volume is low.
- Access control follows the API's auth: the PDF endpoint requires the same token as the detail endpoint.

## Effort
S for phase 1 (a print stylesheet and one button); M total with the server-rendered phase 2.
