# Contract CSV Bulk Import

- **Status:** shipped
- **Depends on:** contract-schema-versioning
- **Built so far:** `ContractCsvImport.jsx`.

## Summary
A third entry mode on Step 4 that imports many agent contracts at once from a CSV file or pasted CSV text. It applies the same schema validation as JSON import, reporting problems per row, so teams who track proposed agents in spreadsheets can load them without hand-converting to JSON.

## Problem
ContractJsonImport handles machine-shaped data, but proposal lists usually live in spreadsheets. Converting a sheet to a JSON array by hand is error-prone and slow, and there is no path today from Excel/Sheets to defined contracts.

## Proposed solution
New component ContractCsvImport.dc.html, mounted from the main page exactly like the other two (`<dc-import name="ContractCsvImport" onadd="{{ addContract }}">`), selectable via a third mode button "Import CSV" next to Enter manually and Import JSON. Expected input: a header row containing `name,description,latency_ms,ucr` (any column order; extra columns ignored), then one contract per row. Parsing handles quoted fields with embedded commas and double-quote escaping; no external library. Validation is all-or-nothing like JSON import: any bad row blocks the whole import and each problem is listed ("Row 3: ucr must be a number between 0 and 1" — row numbers refer to data rows, which is informational, not decorative). On success each row is passed to `onadd` and a muted "N contracts imported." confirmation shows.

## Inputs / Outputs
- Input: CSV text via textarea paste or a Choose file button (`accept=".csv,text/csv"`, FileReader, same pattern as JSON import's hidden input).
- Output: one `{name: string, description: string, latency_ms: number, ucr: number}` per row through `onadd`; numeric fields converted with `Number()` and re-checked with the shared rules (latency_ms finite > 0, ucr finite in [0,1]).
- No new main-page state; imported contracts join `state.contracts` and ride in `intake:submitted` unchanged.

## UI
Mirrors ContractJsonImport's column: a muted 14px instruction line stating the required header, a white/blue-outline Choose file button, a bordered sans textarea (~8 rows, 1px #D2D2D2, 2px radius, placeholder shows the header plus one sample row), and a solid #0672CB "Validate & import" button. Errors as plain #CE1126 sentence lines; success as a plain #636363 line. Third mode button matches the existing modeBtn/modeBtnActive styles. No tables, pills, icons, or divider lines.

## Implementation notes
- Main page changes: extend `entryMode` to a third value `"csv"`, add `csvBtnCls`/`setCsv` in renderVals, one more `<sc-if>` + `<dc-import>` block. Contract shape and `addContract` are untouched.
- The component copies the `validateContract` field rules from ContractJsonImport (component files cannot share JS today; note the duplication in a comment, or lift shared validation into a small `contract-validation.js` loaded via helmet `<script src>` in both — the latter is the better end state and works because helmet scripts mount into head).
- CSV parser is a small state machine over characters (in-quotes flag, `""` escape); reject files with a missing/unknown required header with a single clear error before row validation.
- Controlled textarea + hidden file input follow the existing patterns exactly (React ref, `e.target.value = ""` reset after read).
- dc-import children require HTTP serving, not file://; gap atomics stop at gap24.

## Effort
M — new component plus a small main-page mode extension; the CSV parser and header mapping are the only genuinely new logic.
