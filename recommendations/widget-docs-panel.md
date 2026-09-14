# Widget Docs Panel

- **Status:** dropped
- **Depends on:** none
- **Built so far:** `.dc.html` prototype only; same reason as widget-gallery-previews.

## Summary
When a widget is selected in the Widget Explorer, a documentation section renders beneath the live mount: a short usage paragraph and a plain table of the widget's props. Integrators can see how to mount a widget without reading its source.

## Problem
Each widget's prop interface (callback names, payload shapes, seeding behavior) currently lives only in source files and build reports. Anyone wiring a widget into a page has to reverse-engineer it.

## Proposed solution
Extend the widget registry with per-widget documentation: a `usage` sentence or two (what it does, how it expects to be mounted) and a `props` array of `{name, type, desc}` entries reflecting the real implemented interfaces — e.g. `onadd(contract)` for the importers, `value`/`onchange` payload shapes for the step components, `initial`/`onsave`/`oncancel`/`resetkey` for the manual entry's edit mode. The docs panel renders whenever a widget is selected, below the mounted widget's card.

## Inputs / Outputs
- Input: the selected widget's registry entry (`usage`, `props`).
- Output: rendered documentation only; nothing persisted.

## UI
A "Usage" heading at 16px/700, the usage paragraph as 14px #636363 text, then one row per prop: prop name at 14px/700 #161616, type as muted text, description as muted text, laid out with flex gaps — no table borders, no dividers, no highlighted code chips (prop names are plain bold text).

## Implementation notes
Documentation is static data in `agent-intake/widget-registry.js`, kept accurate by hand when a widget's interface changes (the registry is the single place to update). The panel is one template block driven by `renderVals()` (`docsUsage`, `docsProps`) — no per-widget markup. Prop payload shapes are summarized in prose in `desc`, not as JSON blobs.

## Effort
S — static data plus one template section.
