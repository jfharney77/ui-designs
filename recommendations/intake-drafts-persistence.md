# Intake Drafts Persistence

- **Status:** next (3 of 5)
- **Depends on:** auth-and-roles, intake-status-workflow
- **Built so far:** one unnamed draft autosaved to localStorage (`agent-intake:draft:v1`) with a restore note and Discard. Missing: named, multiple drafts and the resume strip. Once users exist, drafts should be stored per user on the server, not only in the browser.

## Summary
Persist in-progress intakes to localStorage so a refresh or accidental tab close no longer loses everything. Users can name a draft, resume it on load, keep several drafts side by side, and trust that submitting clears the active one.

## Problem
All wizard state (`step`, `contracts`, and every field the other specs add) lives in component memory. A page reload at Step 4 discards defined contracts with no warning. There is also no way to park one intake and start another.

## Proposed solution
A `drafts` layer in the main page. On any state change, the active draft autosaves (debounced ~500ms) to localStorage under a single namespaced key holding all drafts. On load, if drafts exist, the page shows a resume strip above the stepper listing saved drafts (name, current step, last-saved time) with Resume and Delete actions; otherwise the wizard starts clean. A "Save as draft" control lets the user name the current intake (default name "Untitled intake — 3 Jul 2026"). Submitting removes the active draft from storage after the `intake:submitted` event fires.

## Inputs / Outputs
Storage shape, key `agent-intake:drafts` (single JSON document):
- `drafts`: array of `{ id: string (crypto.randomUUID()), name: string, saved_at: ISO string, state: <full serializable wizard state: step, contracts, ideation, stakeholders, approvals, pathDecision, entryMode> }`.
- `active_draft_id`: string | null — which draft autosave writes to.

Outputs:
- Restored wizard state on resume.
- No change to the `intake:submitted` payload; the draft `id` may be included as `draft_id` for downstream correlation.

## UI
- Resume strip: a `.card`-style white box (1px #D2D2D2, radius 4px) above the stepper, one row per draft — name bold 15px, "Spec Design — saved 3 Jul 2026, 14:02" muted 14px, Resume (solid #0672CB) and Delete (white/blue outline) buttons right-aligned. Rows separated by whitespace.
- "Save as draft" as a secondary button next to Back in the card footer, opening a single inline text input + Save button (no modal).
- Autosave feedback: one muted #636363 sentence near the footer, "Saved 14:02." — updated on each write, no spinners or icons.
- Delete asks nothing (drafts are cheap) but the row's Remove pattern matches contracts/stakeholders for consistency.

## Implementation notes
- Wrap every `setState` path that mutates intake data with a `persist()` call in the main `Component`; debounce with a `this.saveTimer` (`clearTimeout`/`setTimeout`) — no external libs, classic JS only.
- Read storage in `componentDidMount`, not the constructor, and guard `JSON.parse` with try/catch (corrupt storage falls back to clean start). Never clear or overwrite localStorage keys outside the `agent-intake:` namespace.
- All state must stay JSON-serializable — handlers and derived values are already excluded because they live in `renderVals()`.
- Child components (`ContractManualEntry`, etc.) need no changes: they hold only transient form state; persistence concerns the lists in the parent.
- `saved_at` display formatting happens in `renderVals()`; store ISO strings.

## Effort
M — no new child components, but it touches every mutating handler, adds load/restore logic, and needs care around debounce, parse failures, and submit-time cleanup.
