# Responsive Mobile Layout

- **Status:** shipped
- **Depends on:** none
- **Built so far:** 760px media block in `styles.css`.

## Summary
Make the intake wizard usable on narrow viewports: the stepper wraps instead of crushing, the card and typography scale down, and footer actions become full-width. An approver can review and sign off from a phone.

## Problem
The layout is desktop-tuned. Below ~760px the five equal-width step boxes compress until their labels clip, the 40px card padding wastes a third of the screen, the Back/Continue pair collides, and the banner's nav links crowd the logo.

## Proposed solution
A single `@media (max-width: 760px)` block in the main page's stylesheet:
- Stepper: the row wraps (`flex-wrap`), each step box taking roughly half the row width, so the five steps form a 2-2-1 grid with full labels.
- Step card: padding drops from 40px to 20px.
- Footer: Back and Continue/Submit stack vertically, full-width, Continue first visually retained by source order within the stacked column.
- Banner: the Products/Solutions/Services/Support links hide; the Dell logo and Sign In remain.
- Page title drops to 30px; body sizes stay at their desktop values (already legible).

## Inputs / Outputs
None — pure CSS; no state, no payload changes.

## UI
Same Dell vocabulary at every width: flat white surfaces, #D2D2D2 borders, blue #0672CB actions, no new decoration. Touch targets (step boxes, buttons) stay at 44px+ height on mobile.

## Implementation notes
- Implemented with class hooks on the page's own elements (`stepRow`, `wzCard`, `wzFooter`, `navLinks`) so media rules never reach into child components.
- Child components (IdeationCanvas, StakeholderMatrix, ExecSignoff, PathDecision, the contract components, CommentsPanel) are **out of scope** — they already use fluid widths and mostly degrade acceptably, but each owns its internal layout; a follow-up pass should audit their form grids below 400px.
- Keep the breakpoint in one place; no per-element inline media logic (inline styles can't carry media queries anyway).

## Effort
S — one media block plus four class hooks.
