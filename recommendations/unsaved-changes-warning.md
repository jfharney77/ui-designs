# Unsaved Changes Warning

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `beforeunload` guard in `App.jsx`.

## Summary
Warn the user before they leave or reload the intake wizard while an intake is in progress, so a stray tab close doesn't silently drop work. With draft autosave in place this is a refresh-safety net rather than the primary protection.

## Problem
The wizard holds all intake state in memory. Closing the tab, navigating away, or reloading mid-intake discards everything without any prompt. Draft persistence recovers most of this, but the autosave is debounced — the last few seconds of typing can still be lost, and the user gets no signal that leaving has consequences.

## Proposed solution
Register a `beforeunload` handler when the wizard mounts. If the intake has any in-progress work (any step field, stakeholder, approval, contract, path decision, or comment entered — or the user has advanced past step 1) and the intake has not been submitted, the handler triggers the browser's native leave-confirmation dialog. After submit or restart, or when no work has been entered, no warning fires.

## Inputs / Outputs
- Input: current wizard state (the same `hasWork()` predicate the draft autosave uses) and the `submitted` flag.
- Output: the browser-native confirmation dialog on unload attempts (`event.preventDefault()` + `event.returnValue = ""`); no custom UI, no data written.

## UI
None — the browser renders its own native dialog; its text is not customizable in modern browsers. No page elements are added, keeping the Dell-clean surface unchanged (no banners, pills, or extra lines).

## Implementation notes
- Add the listener in `componentDidMount` on the main page's logic class and remove it in `componentWillUnmount`.
- Reuse the shared `hasWork()` state predicate so this and drafts-persistence never disagree about what counts as "work".
- The warning intentionally still fires while a draft exists: autosave is debounced (~800 ms), so the freshest keystrokes may not be persisted at unload time. The spec's role is a safety net; the draft is the recovery mechanism.
- Child components need no changes — all intake state is lifted to the main page.

## Effort
S — one guarded event listener pair and a shared predicate.
