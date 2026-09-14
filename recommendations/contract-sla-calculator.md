# Contract SLA Calculator

- **Status:** shipped
- **Depends on:** none
- **Built so far:** derived figures in `ContractManualEntry.jsx`.

## Summary
Live, read-only derived figures in the manual entry form that translate `latency_ms` and `ucr` into plain terms as the user types: a human-readable response time, the resolved-cases percentage, and the number of cases per 1,000 that may need human follow-up. Guarantee aggressiveness becomes visible before the contract is added.

## Problem
`latency_ms 500, ucr 0.99` reads as two abstract numbers. Users routinely over-commit (very low latency with near-1.0 UCR) because nothing in the form shows what those values mean operationally; the aggressiveness only surfaces later, at exec sign-off or in production.

## Proposed solution
Compute derived figures inside ContractManualEntry from the current field state on every keystroke, and render them as plain muted text under the guarantee inputs. Shown only when both guarantee fields parse valid (latency finite and > 0, ucr in [0,1]); otherwise the lines are absent. Purely presentational: no new fields, no change to validation, `onadd`, or the contract object.

Derived figures:
- Human-readable latency: values under 1000 render as "800 ms", larger values as seconds ("3 s", "1.5 s").
- Resolution rate: `ucr * 100` as a percentage.
- Follow-up load: `round((1 - ucr) * 1000)` cases per 1,000 that may need human follow-up (with a zero-case phrasing when ucr is 1).

Rendered as two sentences, e.g. "This contract commits to responding within 800 ms and resolving 95% of cases without human help." / "Up to 50 cases per 1,000 may need human follow-up."

## Inputs / Outputs
- Inputs: existing `latency` and `ucr` field state (strings) in ContractManualEntry; nothing new is captured.
- Outputs: none persisted — the derived text is display-only and does not enter the contract object, main-page state, or the `intake:submitted` event.

## UI
Two 13px muted (#636363) text lines directly below the UCR guarantee input's helper text, updating live as either guarantee field changes. Plain sentences only: no boxes, no pills, no icons, no divider lines, no color-coded warnings. Absent (not grayed) while either field is empty or invalid. Roboto sans like the rest of the form.

## Implementation notes
- Contained to ContractManualEntry.dc.html. Compute the two sentences in `renderVals()` (template holes are dotted lookups only) and gate them with one `<sc-if>` on a `hasDerived` flag.
- The existing controlled inputs already update state per keystroke, so no new handlers are needed.
- Rounding: percentage to two decimals, follow-up cases to whole numbers; singular/plural handled in the sentence builder.
- No new styles beyond the existing `.helper` class; gap atomics in use stay at gap4/gap16.

## Effort
S — display-only computation in one component, no schema, state-flow, or parent-page changes.
