# Contract Autogeneration

- **Status:** later
- **Depends on:** intake-chat-assistant
- **Built so far:** backend only: `POST /api/ai/contracts/suggest`. Missing: the review list in step 4.

## Summary
Generate draft agent contracts from the descriptions written in steps 1 and 2, so the user arrives at step 4 with proposed contracts to review instead of an empty list. Each draft must be explicitly accepted before it counts toward the step 4 gate.

## Problem
Step 4 requires at least one contract (`{name, description, latency_ms, ucr}`) before the intake can continue, but users must invent every field by hand — including numeric guarantees they often have no basis for. The gap between the prose in steps 1–2 and the structured contract format is pure manual translation work.

## Proposed solution
- A "Suggest contracts" secondary button in the step 4 Agent contracts section, enabled when steps 1–2 have content.
- Clicking it sends the ideate/assess text to the backend proxy (`POST /api/contracts/suggest`), which prompts the model to decompose the proposal into 1–4 candidate agents, each with a name, one-sentence description, and *conservative* guarantee suggestions with a stated basis (e.g. "latency_ms: 2000 — involves one retrieval round-trip").
- Drafts render in a review list, visually separate from accepted contracts. Each has "Accept" and "Discard" buttons; Accept runs the same validation as manual entry and appends the contract to the real list via the existing `addContract` path. Nothing enters intake state or the step 4 gate without an accept.
- The user can edit a draft before accepting (fields become inputs on "Edit"), reusing the manual-entry validation rules.

## Inputs / Outputs
- Request: `{ ideate: string, assess: string, existingContracts: [{name}] }` — existing names let the model avoid duplicates.
- Response: `{ drafts: [{ name, description, latency_ms, ucr, rationale }] }`; the proxy validates the payload against the contract schema server-side and drops malformed items before returning.
- Accepted drafts are appended to `state.contracts` identically to manual/JSON entries and flow into the `intake:submitted` event; `rationale` is display-only and never stored.

## UI
- "Suggest contracts" as a third action next to "Enter manually" / "Import JSON", same flat toggle-button styling (1px border, 2px radius, blue text when active).
- Draft cards mirror the existing contract boxes (1px #D2D2D2 border, 2px radius, bold name, muted description and guarantees line) with the rationale as a plain muted sentence and three buttons: "Accept" (solid #0672CB), "Edit" and "Discard" (white/blue-border secondary).
- A plain muted status line while generating ("Drafting contract suggestions…"); errors as one plain #CE1126 sentence. No spinners beyond the status line, no pills, no icons.

## Implementation notes
- Model: `claude-sonnet-5` with a JSON-output tool schema — structured decomposition of prose into multiple contracts benefits from the stronger model; a single call per click keeps cost bounded.
- Enforce schema at the proxy (same rules as the ContractJsonImport validator: non-empty strings, latency_ms > 0, ucr in [0,1]) so the client never trusts model output directly.
- Failure handling: on error/timeout the section shows "Suggestions unavailable — add contracts manually or import JSON." and both existing entry paths are unaffected.
- Privacy: same proxy policy as the chat assistant — no message-body logging; intake prose leaves the browser only for this call.

## Effort
M — prompt plus one endpoint plus a review-list UI; reuses the existing contract validation and `addContract` flow, but draft editing adds form state.
