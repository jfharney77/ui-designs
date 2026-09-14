# Wizard Keyboard Navigation

- **Status:** shipped
- **Depends on:** none
- **Built so far:** Alt+Arrow handler in `App.jsx`; Continue goes through the server gate check.

## Summary
Navigate the intake wizard between steps from the keyboard: Alt+ArrowRight advances (respecting every gate), Alt+ArrowLeft goes back. Power users move through a review or a re-check without reaching for the mouse.

## Problem
Step navigation is mouse-only today. Reviewers who page back and forth between steps (checking the summary against earlier entries, re-reading stakeholder stances before sign-off) have no keyboard path, and the Continue/Back buttons sit below long step content.

## Proposed solution
A single global `keydown` listener on the page:
- Alt+ArrowRight — same behavior as clicking Continue: runs the current step's gate (blockers on step 2, approval on step 3, contracts on step 4) and either advances or shows the existing gate-error line.
- Alt+ArrowLeft — same as Back.
- Keystrokes are ignored when focus is inside an `input`, `textarea`, or `select`, so typing in forms is never hijacked.
- No shortcut for Submit — the final action stays an explicit click.
- No other bindings, and no visible shortcut legend: the UI stays clean; shortcuts are documented here.

## Inputs / Outputs
- Input: `keydown` events with `altKey`; the active element's tag name.
- Output: the same state transitions the Continue/Back buttons produce, including gate errors. Nothing new lands in the submit payload.

## UI
No visible change. Gate failures triggered by keyboard use render in the existing plain red error line (which carries `role="alert"` from the accessibility pass, so screen readers announce it).

## Implementation notes
- Refactor the Continue/Back logic out of `renderVals()` into class methods (`goNext()`, `goBack()`, `gateMessage()`) so button handlers and the key handler share one implementation — no duplicated gate rules.
- Add the listener in `componentDidMount`, remove it in `componentWillUnmount`; call `preventDefault()` only on the two handled combinations.
- Alt was chosen over bare arrows (which would fight text-cursor movement) and Ctrl (browser tab shortcuts).
- Child components are unaffected; their internal inputs swallow keys naturally via the focus guard.

## Effort
S — one listener plus a refactor that the implementation needed anyway.
