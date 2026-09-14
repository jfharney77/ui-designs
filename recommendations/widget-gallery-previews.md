# Widget Gallery Previews

- **Status:** dropped
- **Depends on:** none
- **Built so far:** `.dc.html` prototype only. The Widget Explorer mounts Claude Design components, which the React rebuild does not ship.

## Summary
The Widget Explorer gains a gallery of flat cards, one per registered widget, alongside the existing dropdown. Users can scan every available widget at a glance and click a card to select it, instead of recalling names from a closed dropdown.

## Problem
The explorer's dropdown hides the widget inventory until opened and gives no context about what each widget does. With ten widgets and more coming, discovery needs a browsable surface.

## Proposed solution
Render a card grid under the dropdown, driven by the same widget registry and the same search filter. Each card shows the widget's display name and a one-line description. Clicking a card sets the same `selected` state the dropdown sets, so the two controls stay interchangeable. The gallery hides cards that the live search filter excludes.

## Inputs / Outputs
- Input: the widget registry (`window.WidgetRegistry`) — id, label, one-line description per widget — and the current search query.
- Output: the shared `selected` state; no new data is produced or persisted.

## UI
A CSS grid (`repeat(auto-fill, minmax(280px, 1fr))`, 12px gap) of flat white cards: 1px #D2D2D2 border, 4px radius, 16px padding, widget name at 15px/700, description as muted #636363 14px text. Hover: border turns #0672CB and cursor becomes pointer. The selected widget's card keeps a #0672CB border. No pills, no icons, no dividers, sans only.

## Implementation notes
The registry moves out of the page's logic class into `agent-intake/widget-registry.js` (loaded from `<helmet>`, exposed as `window.WidgetRegistry`) so the gallery, dropdown, and docs panel share one source of truth. Cards are an `<sc-for>` over the filtered registry computed in `renderVals()`; each row carries a click handler that calls the existing selection setter. No component files change.

## Effort
S — presentation over existing state; one new static registry file.
