# Approval Delegation

- **Status:** shipped
- **Depends on:** exec-signoff-approvals
- **Built so far:** delegate name and reason in `ExecSignoff.jsx`.

## Summary
Let a named approver delegate their exec sign-off to a named delegate, with a reason, recorded alongside the approval itself. The audit trail then shows both who was accountable and who actually decided.

## Problem
The exec sign-off record assumes the accountable approver personally enters the decision. In practice executives are unavailable and a chief of staff or deputy signs in their place; today that substitution is invisible — the record either names the wrong person or silently misattributes the decision.

## Proposed solution
Extend the Step 3 approval entry with an optional delegation block. When the person recording the decision is not the accountable approver, they enable "Recorded by a delegate" and supply the delegate's name and a delegation reason. The approval keeps the accountable approver as `approver`; the delegate is stored separately and rendered in the approval row ("Recorded by J. Rivera on behalf of A. Chen — travel, pre-authorized by email"). Delegated approvals gate Continue exactly like direct ones; delegation changes attribution, not authority.

## Inputs / Outputs
Added to each approval entry (see exec-signoff-approvals.md for the base shape):
- `delegated`: boolean, default false.
- `decided_by`: string, required when `delegated` — the person who actually recorded the decision.
- `delegation_reason`: string, required when `delegated` — why the approver did not sign personally.

Outputs: the fields ride inside each entry of the `approvals` array, and therefore inside the step-3 object passed to the integrator and the `intake:submitted` event detail. No separate event.

## UI
Inside the approval entry form:
- A checkbox row "Recorded by a delegate" (native checkbox, 14px label, #161616).
- When checked, two additional fields appear: "Delegate name" text input and "Delegation reason" text input, styled like the other inputs (1px #D2D2D2, radius 2px, padding 10px 12px, 14px sans).
- In each approval row, delegation renders as one muted #636363 14px sentence under the decision line — plain text, no badge, pill, or icon.
- Validation failures (empty delegate name or reason while checked) are plain red #CE1126 sentences with the other form errors.

## Implementation notes
- Lives entirely inside the Step 3 component (`ExecSignoff.dc.html`); no new component and no main-page state change — the fields travel inside the existing approval entries.
- The conditional requirement mirrors the existing comment-required-on-reject rule: validate only when `delegated` is true, and strip `decided_by`/`delegation_reason` to trimmed strings before adding.
- Checkbox is a controlled input: `checked` bound from state, `onChange` toggles and clears the two fields (and their errors) when unchecked.
- Display formatting of the delegation sentence happens in `renderVals()`; store raw fields, render composed text.

## Effort
S — two conditional fields, one checkbox, one extra validation rule, and a display line inside an already-planned component.
