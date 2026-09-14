# Intake Archive Search

- **Status:** later
- **Depends on:** intake-dashboard
- **Built so far:** nothing.

## Summary
Plain filtering over submitted intakes on the dashboard: a text search plus status and date filters that narrow the list as you type. Finds a known record fast — distinct from similar-intake-search.md, which is semantic discovery of related work.

## Problem
Once more than a screenful of intakes exist, the dashboard list (intake-dashboard.md) becomes scroll-and-scan. There is no way to jump to "the triage agent one from March" or see only records awaiting sign-off.

## Proposed solution
A filter row at the top of the dashboard list: a text input, a status select, and a date-range pair. Filtering is exact/substring, applied client-side to the fetched list in v1 (the dataset is small); the spec reserves matching query parameters (`?q=&status=&from=&to=`) on `GET /api/intakes` so the same UI can push filtering server-side when volume demands it.

Text matches case-insensitively against title, contract names, and contract descriptions. Filters compose with AND. The list shows a plain muted count sentence ("4 of 23 intakes") and a "Clear filters" secondary button when any filter is active. No match: one muted sentence, "No intakes match."

## Inputs / Outputs
- Reads: the already-fetched `GET /api/intakes` list; future server-side mode sends `q`, `status`, `from`, `to` query params returning the same shape.
- No writes. Filter state (text, status, from, to) lives in page component state and is not persisted.

## UI
One row above the list: text input (flex-grow), status select, two date inputs — all Dell-styled (1px #D2D2D2 borders, 2px radius, 10-12px padding, white). Active filtering announced only by the plain count sentence. No chips, no pills, no filter tags, no icons; "Clear filters" is the standard white/blue-outline secondary button.

## Implementation notes
- Pure `renderVals` computation: filter the cached list into row objects each render; controlled inputs with onChange handlers reading `e.target.value`.
- Date inputs are `<input type="date">`; compare against `submitted_at` ISO strings by date part.
- Keep this decoupled from similar-intake-search.md: no embeddings, no ranking — deterministic filtering only.
- Works unchanged against the offline sample dataset.

## Effort
S — client-side filtering and three controls on an existing page.
