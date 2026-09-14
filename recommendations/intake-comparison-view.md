# Intake Comparison View

- **Status:** later
- **Depends on:** intake-dashboard
- **Built so far:** nothing.

## Summary
Put two intakes side by side — fields and contracts aligned in two columns — so reviewers can compare a new proposal against a similar or competing one before deciding how to proceed.

## Problem
Judging an intake often means holding another one in your head: a near-duplicate found earlier, or two proposals competing for the same delivery slot. The dashboard shows one record at a time; comparison is manual and error-prone.

## Proposed solution
Inside the dashboard's detail view (intake-dashboard.md), a "Compare with" select listing every other intake by title. Choosing one splits the detail area into two equal columns: the open intake on the left, the chosen one on the right. Each column shows the same sections in the same order — title, submitted date, status, steps, then contracts in the wizard's flat bordered boxes — so the eye can move horizontally. Choosing the placeholder option collapses back to single view. Read-only; no merge or diff semantics in v1.

## Inputs / Outputs
- Reads: the already-fetched list plus `GET /api/intakes/{id}` for the comparison target (cached client-side after first fetch).
- No writes. State is one field: the comparison target id (empty = single view).
- Contracts are not row-matched between columns in v1 — each column lists its own contracts in order.

## UI
Two-column CSS grid (equal widths, 24px gap) inside the existing detail card; below ~800px the columns stack. Each column headed by the intake title in 20px weight-400 text. Same Dell rules as everywhere: flat white, #D2D2D2 borders, plain text status (no pills), no divider lines between sections — whitespace only. The select is Dell-styled (1px #D2D2D2, 2px radius, white).

## Implementation notes
- Comparison target held in the dashboard page's component state; `renderVals` exposes two precomputed column objects with identical shape so the template is one reusable block per column (`sc-if` on the right column's presence).
- The "Compare with" options array excludes the currently open intake; computed in `renderVals`.
- No new endpoints; works against intake-backend-api.md as specced, and against the sample dataset offline.

## Effort
S — client-side state and layout inside an existing page; no backend changes.
