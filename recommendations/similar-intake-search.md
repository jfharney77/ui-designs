# Similar Intake Search

- **Status:** later
- **Depends on:** intake-backend-api
- **Built so far:** backend only: `POST /api/ai/similar` (TF-IDF, not semantic). Missing: the client panel.

## Summary
Semantic search over past submitted intakes that surfaces likely duplicates and prior art while a new intake is being written. Submitters and reviewers see related work before effort is spent, instead of discovering overlap at exec sign-off or later.

## Problem
Every intake starts blind. There is no record search, so duplicate agent proposals and near-misses (same use case, different wording) are only caught by reviewer memory — and the `intake:submitted` event currently vanishes into whatever handler consumes it, leaving no queryable history.

## Proposed solution
- Persist submitted intakes: a small backend service consumes `intake:submitted` payloads (`POST /api/intakes`) and stores `{id, submittedAt, ideate, assess, contracts[]}`.
- On write, the service embeds a concatenation of the intake's text fields and contract names/descriptions and stores the vector in a lightweight index (SQLite + a vector extension, or an in-process HNSW file — corpus is hundreds of rows, not millions).
- While a user works on steps 1–2, the client debounces the current text (2s idle, min 200 chars changed) to `POST /api/intakes/search`, which embeds the query and returns the top 5 matches above a similarity floor.
- Matches display as passive suggestions — nothing blocks the flow; the user judges relevance and can open a match to read its full record. A reviewer at step 3 sees the same list against the finished draft.
- No generative model in the loop: retrieval only, so results are fast, cheap, and deterministic.

## Inputs / Outputs
- Search request: `{ text: string }`; response: `{ matches: [{ id, title, submittedAt, score, snippet }] }` where `title` is the first contract name or a truncated first line of the ideate text.
- Store request: the unchanged `intake:submitted` event detail plus a server-assigned id.
- Nothing lands in intake state; the feature is read-only advice. Optionally, a user can attach `relatedIntakeIds: string[]` to the submission if they explicitly mark a match as related.

## UI
- A "Similar past intakes" section under the step 1/2 form, hidden until there is at least one match.
- Each match: a flat white box, 1px #D2D2D2 border, 2px radius — bold title line, muted snippet, muted date. A "View" secondary button (white, blue border) opens the full record in a plain modal; a "Mark as related" secondary button attaches the id.
- Empty/error states are silent (the section simply doesn't render) — search is assistance, not a gate. Roboto sans, no icons, no score badges, no highlighted matching terms.

## Implementation notes
- Embeddings: a hosted embedding model via the backend (e.g. voyage-3 or an equivalent the org already licenses); vectors ~1k dims, one call per submit and one per debounced search. No `claude-*` generation call needed.
- Cost/latency: embedding calls are single-digit milliseconds of compute and fractions of a cent; debounce keeps search volume proportional to typing pauses, not keystrokes.
- Failure handling: if the search service is down the section never appears; if the store call fails on submit, the submission itself still succeeds and the service retries from a dead-letter queue.
- Privacy: the index holds the same data as the submission event — access-control the search API identically to whatever consumes submissions; snippets are served only to authenticated intake users.

## Effort
L — first persistent storage in the project (store + index + two endpoints + debounce client), even though each piece is individually simple.
