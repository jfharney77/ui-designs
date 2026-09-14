# Intake Risk Scoring

- **Status:** later
- **Depends on:** none
- **Built so far:** backend only: `POST /api/ai/risk` (rules plus optional model flags). Missing: flags on step 3.

## Summary
An automated risk read on a proposal — feasibility of the described agent and aggressiveness of its contract guarantees — rendered as explainable flags on the Exec Sign-off step. Executives approve with a structured risk picture instead of prose alone.

## Problem
Step 3 asks a named approver to sign off, but gives them nothing beyond the steps 1–2 text. Contract guarantees defined in step 4 are unreviewed numbers: a `ucr` of 0.99 with `latency_ms` of 50 sails through unless a human happens to notice. There is no consistent basis for comparing risk across intakes.

## Proposed solution
- When the user reaches step 3 (and again whenever contracts change afterward), the client asks the backend proxy (`POST /api/intakes/risk`) for an assessment.
- Two layers, deliberately separated:
  1. **Deterministic checks** (pure code, no model): guarantee aggressiveness rules — `ucr >= 0.99`, `latency_ms < 200` combined with `ucr >= 0.95`, contract count vs. described scope, missing step text. These always run and never vary.
  2. **Model review** (`claude-haiku-4-5-20251001`): classifies feasibility concerns from the prose — vague success criteria, dependencies on systems not mentioned, scope larger than a single agent — returning a fixed-taxonomy list of flags with one-sentence evidence each.
- Output is flags, not a single opaque score: each flag has a severity (`note`/`caution`/`high`), a plain-language statement, and the evidence text. A summary line counts them.
- Strictly advisory human-in-the-loop: the approver sees flags and approves or sends back; nothing is auto-blocked, and the approver can dismiss individual flags (dismissals are recorded).

## Inputs / Outputs
- Request: `{ ideate, assess, contracts: [{name, description, latency_ms, ucr}] }`.
- Response: `{ flags: [{ id, source: "rule"|"model", severity, statement, evidence }] }`.
- The flag list, plus any dismissals `{flagId, dismissedBy}`, is attached to intake state and included in the `intake:submitted` event detail as `risk`, so downstream consumers see what the approver saw.

## UI
- A "Risk review" section in the step 3 card, above the Continue button. Summary sentence first ("3 flags: 1 high, 2 caution."), then one flat bordered box per flag (1px #D2D2D2, 2px radius): severity word in bold — #CE1126 for high, #161616 otherwise — followed by the statement, with the evidence as a muted second line.
- "Dismiss" as a small secondary button per flag; dismissed flags collapse to a single muted line ("2 dismissed flags") that expands on click.
- While loading: one muted line "Reviewing proposal…". On service failure: "Automated risk review unavailable." and the deterministic rule results still render (they run client-side too as a fallback). No gauges, no color meters, no numeric scores.

## Implementation notes
- Model: `claude-haiku-4-5-20251001` — fixed-taxonomy classification with short outputs is exactly the cheap-model case; a full assessment is one call of ~1–2k tokens.
- Determinism where it matters: the guarantee rules are code so identical contracts always flag identically; the model layer is temperature-0 with a closed flag taxonomy to minimize variance.
- Failure handling: model layer optional; rules layer duplicated client-side so step 3 never shows nothing due to an outage.
- Privacy: same proxy, no body logging; flags contain quoted intake text, so they inherit the intake's access scope.

## Effort
M — the rules layer and UI are small; the work is the flag taxonomy, the prompt, and threading `risk` through state and the submission event.
