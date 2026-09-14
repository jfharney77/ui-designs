# Path Recommendation Engine

- **Status:** later
- **Depends on:** intake-risk-scoring
- **Built so far:** backend only: `POST /api/ai/path`. Missing: pre-selection in step 5.

## Summary
At step 5, recommend a delivery path for the specified agent(s) — with a written rationale — computed from everything the intake has gathered: step text, contracts, and risk flags. The user sees a defensible starting position instead of an unassisted decision, and can override it freely.

## Problem
Path Decision is the intake's final human choice, but the wizard offers no analysis to support it. The person deciding must mentally re-synthesize the proposal, the guarantees, and the risk picture. Decisions are inconsistent across intakes and the reasoning is never captured for the record.

## Proposed solution
- Define a closed set of delivery paths as configuration (e.g. `build-new`, `extend-existing`, `buy-integrate`, `pilot-first`, `defer`), each with a one-line definition. The set is data, not code, so it can change without redeploying.
- When step 5 opens, the client calls the backend proxy (`POST /api/intakes/recommend-path`). The prompt contains the path definitions, the intake's step text, the contract list, and the risk flags from the step 3 review; the model must choose exactly one path id and produce a rationale (3–5 sentences) plus per-path one-line notes on the paths it rejected.
- The recommendation renders pre-selected in the path chooser with its rationale beside it. The user can pick any other path; doing so reveals an optional "Reason for override" text field. Accept requires an explicit click either way — the recommendation never submits itself.
- The chosen path, the recommendation, and any override reason are all recorded, so downstream consumers can measure how often humans diverge from the engine.

## Inputs / Outputs
- Request: `{ ideate, assess, contracts: [...], risk: { flags: [...] }, paths: [{id, definition}] }`.
- Response: `{ recommendedPath: string, rationale: string, rejected: [{id, note}] }` — proxy validates `recommendedPath` against the configured ids.
- Intake state gains `pathDecision: { chosen, recommended, rationale, overrideReason? }`, included in the `intake:submitted` event detail.

## UI
- Step 5 card shows the path options as flat selectable boxes (same pattern as the wizard's step boxes: 1px #D2D2D2 border, 2px radius; selected = 1px #0672CB border with bold blue text), one per configured path with its definition as a muted line.
- The recommended option carries a plain bold line "Recommended" above its definition (text only — no badge, pill, or tint) and the rationale renders as normal paragraphs beside the chooser.
- Override reason: a plain textarea (1px #D2D2D2, 2px radius) that appears only when the selection differs from the recommendation. Submit remains the existing solid #0672CB button. On service failure, the chooser renders with nothing pre-selected and a muted line "No recommendation available." — the decision is still fully makeable.

## Implementation notes
- Model: `claude-sonnet-5` — this is judgment synthesis across several inputs where rationale quality is the product; one call per intake keeps cost trivial. Temperature 0 for repeatability given identical inputs.
- Guard the closed set: if the model returns an unknown path id the proxy retries once with a corrective message, then falls back to "no recommendation" rather than guessing.
- Failure handling: the step is identical to today's manual decision when the service is down; recommendation is enhancement only.
- Privacy: same proxy policy; the recorded rationale becomes part of the intake record and inherits its access controls.

## Effort
M — one endpoint and prompt, a path-chooser UI that step 5 needs anyway, plus state/event threading; depends on risk scoring existing for best results but works without it.
