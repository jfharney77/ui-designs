# Widget Props Playground

- **Status:** dropped
- **Depends on:** none
- **Built so far:** `.dc.html` prototype only; same reason as widget-gallery-previews.

## Summary
A JSON textarea next to a selected widget in the Widget Explorer lets the user supply prop values and re-mount the widget with them. Component authors and integrators can exercise seeding behavior (prefilled forms, comment lists, contract arrays) without writing a test page.

## Problem
Widgets accept data props (`value`, `comments`, `contracts`, `initial`, `label`, `filename`) that only show their effect when a parent passes them. The explorer previously mounted every widget bare, so seeded states were untestable interactively.

## Proposed solution
When a widget is selected, show a "Props" textarea seeded with `{}`. Apply parses the JSON and re-mounts the widget with the parsed values passed through to its `dc-import` attributes. Only JSON-serializable props participate; function props (`onadd`, `onchange`, `onsave`, `oncancel`, `onaccept`) remain page-provided handlers that log to the console, so behavior stays observable in devtools. Invalid JSON shows one plain red error line and leaves the current mount unchanged. Reset clears back to `{}` and re-mounts bare.

## Inputs / Outputs
- Input: a JSON object from the textarea, e.g. `{"initial": {"name": "Triage agent", "description": "…", "latency_ms": 800, "ucr": 0.95}}`.
- Output: the widget re-mounted with those props; console logs from its callbacks.

## UI
"Props" heading 16px/700, an 8-row full-width textarea (1px #D2D2D2, 2px radius, 14px sans — no monospace), an Apply primary button and Reset secondary button in a flex row, errors as one #CE1126 14px line. Sits under the docs panel.

## Implementation notes
Because DC children read seeding props at mount, Apply must force a re-mount: clear `selected`, then restore it on a short timeout so the `<sc-if>` unmounts and remounts the `dc-import`. Every mount block passes the shared playground holes (`value`, `label`, `comments`, `contracts`, `filename`, `initial`) — widgets ignore props they don't read, and `undefined` values leave standalone fallbacks intact. Known limitation: props must be JSON; functions and non-serializable values are not supported by design.

## Effort
M — remount plumbing and shared prop holes across all mounts.
