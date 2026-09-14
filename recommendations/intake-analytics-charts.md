# Intake Analytics Charts

- **Status:** later
- **Depends on:** intake-dashboard, intake-status-workflow
- **Built so far:** nothing in React; prototype in `design_reference/Intake Analytics.dc.html`.

## Summary
A read-only analytics page with a handful of simple charts over submitted intakes: volume by status, contracts per intake, and distributions of the contract guarantees. Gives owners a quick read on pipeline health and how aggressive proposed guarantees are.

## Problem
Even with persistence (intake-backend-api.md) and a dashboard list (intake-dashboard.md), there is no aggregate view. Questions like "how many intakes are waiting on sign-off" or "what latency guarantees are people actually proposing" require reading records one by one.

## Proposed solution
A new static page, `Intake Analytics.dc.html`, in the same directory and visual system as the wizard. On load it fetches `GET /api/intakes` and computes all aggregates client-side — no new backend endpoints in this spec. Charts are rendered as plain divs with CSS-sized bars, not a chart library and not decorative SVG.

Charts (top to bottom, one flat white card each):
- Intakes by status — horizontal bars, one per status, count as plain text at the bar end.
- Contracts per intake — horizontal bars bucketed 0, 1, 2, 3, 4+.
- Latency guarantee distribution — buckets (≤250 ms, 251–500, 501–1000, >1000) across all contracts.
- UCR guarantee distribution — buckets (<0.90, 0.90–0.95, 0.95–0.99, ≥0.99) across all contracts.

## Inputs / Outputs
- Reads: `GET /api/intakes` → array of {id, submitted_at, status, title, contracts}. All bucketing happens in the page.
- No writes. Fetch failure falls back to a built-in sample dataset with one muted sentence, "Showing sample data — backend offline."
- Empty state (zero intakes): one muted sentence, "No intakes submitted yet."

## UI
Same chrome as the wizard: white nav with the Dell logo image and links, 40px Roboto Light title ("Intake Analytics"), gray #F5F6F7 page background, flat white cards with #D2D2D2 1px borders and 4px radii. Bars are solid Dell blue #0672CB rectangles on white with 2px radius; labels and counts are plain #161616/#636363 text. No gridlines, no legends, no gradients, no icons, no pills, no serif fonts.

## Implementation notes
- New `.dc.html` sharing `./support.js` and `./delllogo.png`; data loads in `componentDidMount` via `fetch`, aggregates computed in `renderVals` (template holes are dotted lookups only — expose per-bar objects with a precomputed CSS width percentage string).
- Bar width = count / max(count in chart) × 100%, so every chart fills its card regardless of volume.
- Gap atomics stop at 24px — define larger gaps in the helmet style block.
- Serve over HTTP locally (`python3 -m http.server`), matching the rest of the app.

## Effort
M — one new page, pure client-side aggregation against an existing endpoint.
