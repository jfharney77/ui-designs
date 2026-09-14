# Stakeholder Alignment Matrix

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `StakeholderMatrix.jsx`; the blocker gate is enforced server-side.

## Summary
Build out Step 2 (Assess & Align) with a roster of named stakeholders, each recording a role and a stance on the proposal. A readiness summary shows at a glance whether the intake is aligned enough to move toward sign-off.

## Problem
Step 2 renders the generic placeholder zone. "Assess and align" is currently an honor-system click — there is no record of who was consulted, what they said, or whether open concerns exist when the intake reaches Exec Sign-off.

## Proposed solution
A stakeholder list managed on the main page (same pattern as Step 4's contracts list: rows with a Remove button, an add form below). Each stakeholder has a name, role, stance, and optional notes. Above the list, a one-line readiness summary is computed from stances, e.g. "4 stakeholders: 3 aligned, 1 concern, 0 blockers." Continue from Step 2 is allowed with concerns but blocked while any stance is `blocker` (plain red sentence on attempt, mirroring the Step 4 gate).

## Inputs / Outputs
Captured into main state as `stakeholders: []`, each entry:
- `name`: string, required, non-empty.
- `role`: string, required (free text, e.g. "Support Ops lead").
- `stance`: enum `"align" | "concern" | "blocker"`, required, defaults to `align`.
- `notes`: string, optional — the substance of a concern/blocker.

Outputs:
- `stakeholders` array included in the `intake:submitted` event `detail`.
- Derived `readiness` counts rendered in the UI (not stored; recomputed in `renderVals()`).

## UI
Inside the step card:
- Readiness summary as one plain 14px sentence (#161616), only when the list is non-empty.
- Stakeholder rows reuse the `.contractBox` pattern: 1px #D2D2D2 border, radius 2px, name bold 15px, role and notes muted 14px, stance as plain text within the row ("Stance: concern"), white/blue-outline Remove button right-aligned.
- Add form below the rows: Name and Role text inputs, Stance as a `<select>` (1px #D2D2D2, radius 2px, padding 10px 12px, sans via the existing `button,input,select,textarea{font-family:inherit}` rule), Notes textarea, then a solid #0672CB "Add stakeholder" button.
- Validation failures (missing name/role) as plain red #CE1126 sentence lines. No pills, no icons, no divider lines; stance is text, not a colored badge.

## Implementation notes
- Implement the add form as a child component `StakeholderEntry.dc.html` mounted via `<dc-import name="StakeholderEntry" onadd="{{ addStakeholder }}"></dc-import>` — same contract as `ContractManualEntry` (lowercase `onadd` prop; HTML attributes lose case). Rows and readiness stay in the main page.
- Gate logic goes in the existing `next` handler: `if (step === 2 && this.state.stakeholders.some(s => s.stance === "blocker")) { set step2Error; return; }` — copy of the Step 4 gating shape.
- Readiness string is assembled in `renderVals()` (template holes cannot contain expressions).
- Remember `dc-import` children fail to load over `file://`; test via `python3 -m http.server`.

## Effort
M — one new child component plus main-page list state, gating, and summary; all patterns already exist in Step 4 to copy from.
