# Handoff: Agent Intake Process

## Overview
A five-checkpoint, human-in-the-loop wizard that takes an AI-agent proposal from raw
idea to a committed delivery path. The five gated steps are:

1. **Ideate** — capture the raw idea (problem, opportunity, why an agent).
2. **Assess & Align** — stakeholder roster + readiness summary; blockers gate progress.
3. **Exec Sign-off** — recorded approval decisions; needs ≥1 approval, 0 rejections.
4. **Spec Design** — define one or more *agent contracts* (name, description, latency, UCR); manual, JSON, or CSV entry.
5. **Path Decision** — review the full record, score delivery paths, pick one with a justification, submit.

Submission emits an `intake:submitted` event and POSTs the payload to a backend.
The whole thing is styled to look like **Dell Technologies Support**.

## About the Design Files
The files in `design_files/` are **design references created in HTML** — prototypes that
show the intended look and behavior. They are **not** production code to copy verbatim.
They are authored as "Design Components" (`.dc.html`), a lightweight streaming-template
format that runs in a specific preview runtime (`support.js`); it is **not** React/Vue and
will not drop into your app as-is.

Your task is to **recreate these designs in your target codebase** (React, Vue, SwiftUI,
native, etc.) using its established patterns, component library, and state management —
or, if no environment exists yet, pick the most appropriate framework and implement there.
Treat the `.dc.html` markup and logic as the spec for structure, copy, tokens, and behavior.

The **plain `.js` files are portable and framework-agnostic** — `contract-schema.js`
(validation + versioned migration) and `widget-registry.js` (component catalog) have no
DOM dependencies and can be reused directly.

## Fidelity
**High-fidelity (hifi).** Colors, typography, spacing, radii, and interactions are final.
Recreate the UI pixel-accurately using your codebase's libraries, mapping the tokens in
the *Design Tokens* section (and the reusable skill file) onto your system.

## Design Tokens

All tokens are lifted directly from the prototypes. A machine-readable, reusable version
lives in **`dell-support-style.skill.md`** in this folder — see *The Look-and-Feel Skill* below.

### Color
| Token | Hex | Use |
|---|---|---|
| Dell blue (primary) | `#0672CB` | primary buttons, active/selected states, links, accents |
| Dell blue hover | `#0059A8` | primary button hover, link hover |
| Blue tint | `#EBF5FC` | selected/done backgrounds, secondary-button hover |
| Ink | `#161616` | primary text |
| Muted | `#636363` | secondary text, placeholders, meta |
| Border | `#D2D2D2` | all 1px borders and dividers |
| Surface | `#FFFFFF` | cards, header, inputs |
| Page background | `#F5F6F7` | app canvas behind cards |
| Error red | `#CE1126` | validation + error text |
| White | `#FFFFFF` | text on primary buttons |

### Typography
- **Font family:** `"Roboto", "Helvetica Neue", Arial, sans-serif` (Google Fonts Roboto, weights 300/400/500/700).
- **Page title:** 40px / weight 300 / line-height 1.2 (30px at ≤760px).
- **Step / card title:** 28px / weight 400 / line-height 1.25.
- **Section heading:** 16px / weight 700.
- **Field label:** 14px / weight 700 / ink.
- **Body:** 15–16px / weight 400 / line-height ~1.5, muted for descriptions.
- **Controls & small text:** 14px; fine print / meta 14px muted; buttons 14px weight 700 (small variant 13px).
- Long text blocks are capped at `max-width: 64ch`.

### Spacing & layout
- Content column: `width: min(960px, 92vw)`, centered; top header bar inner width `min(1180px, 94vw)`.
- Header height 56px. Section vertical padding 48px (intro) / 32px 0 80px (content).
- Card internal padding 40px (`.wzCard`), 20px at ≤760px.
- Vertical rhythm between blocks: 28–32px; small gaps 8/12/16px.

### Radius, borders, shadows
- **Radius:** `2px` for controls (buttons, inputs, step chips, contract rows), `4px` for cards. No large/pill radii.
- **Borders:** 1px `#D2D2D2` default; 1px `#0672CB` for active/selected. **Flat design — no shadows.**

### Components (recurring)
- **Primary button:** bg `#0672CB`, white text, 1px `#0672CB`, radius 2px, padding 12px 24px, weight 700; hover bg `#0059A8`.
- **Secondary button:** white bg, `#0672CB` text + border; hover bg `#EBF5FC`. Small variant: 13px, padding 8px 16px.
- **Input / select:** 1px `#D2D2D2`, radius 2px, padding 10px 12px, 14px; select capped `max-width: 420px`.
- **Step chip:** flex-equal cells, min-height 48px, radius 2px, muted by default; **active** = blue border + blue bold text; **done** = blue border + `#EBF5FC` bg + `✓` mark.
- **Card:** white, 1px `#D2D2D2`, radius 4px.
- **Done badge:** 56px circle, `#0672CB` bg, white `✓`.

## Screens / Views

### Global chrome (top header)
- White bar, 56px tall, 1px bottom border `#D2D2D2`.
- Left: **Dell Technologies logo** (`delllogo.png`, 182×28, rendered at height 28px) + nav links *Products / Solutions / Services / Support*. "Support" is active (blue, bold).
- Right: muted "Sign In".
- Hidden on print and on the mobile breakpoint (`.navLinks` hidden ≤760px).

### Intro block
White band; page title "New agent intake process" + muted one-line subtitle. Below it, on the `#F5F6F7` canvas, sits the step tracker and the active step card.

### Step tracker
Row of five equal step chips (Ideate, Assess & Align, Exec Sign-off, Spec Design, Path Decision). Completed steps show `✓` + blue tint; current is blue-bordered bold; upcoming are muted. Wraps to 45% cells ≤760px.

### Step cards (one visible at a time)
The active card renders a step title + description, then the step's body:
- **Step 1 Ideate** → `IdeationCanvas` (problem / opportunity / rationale) + an intake-type `select` that seeds a starting draft.
- **Step 2 Assess & Align** → `StakeholderMatrix` (roster + readiness counts).
- **Step 3 Exec Sign-off** → `ExecSignoff` (approval records).
- **Step 4 Spec Design** → contract list + `ContractManualEntry` / `ContractJsonImport` / `ContractCsvImport` (mode tabs) + `ContractExport`.
- **Step 5 Path Decision** → read-only summary rows + `PathDecision` grid.
- Every step also mounts a `CommentsPanel`.
- Footer: **Back** (secondary, hidden on step 1) left; **Continue to <next>** (primary) or **Submit intake** (step 5) right. Gate errors render in red above the footer.

### Submitted state
Centered card: 56px blue `✓` badge, "Intake submitted", muted explanation, backend status line, and a secondary "Start a new intake" button.

## Interactions & Behavior
- **Gating** (`gateMessage`): step 2 blocked while `readiness.blockers > 0`; step 3 needs `signoff.approved`; step 4 needs ≥1 contract; submit needs a decided path + justification. Blocked attempts show a red inline message; nothing advances.
- **Keyboard:** `Alt+←` / `Alt+→` move between steps (ignored while typing in a field).
- **Draft persistence:** state is debounced-saved (800ms) to `localStorage` key `agent-intake:draft:v1`; restored on load with a "Draft from … restored / Discard draft" affordance. `beforeunload` warns if there's unsaved work.
- **Submit:** emits `CustomEvent("intake:submitted", {detail: payload})`, `console.info`s it, and `POST`s JSON to `http://localhost:8500/api/intakes`; shows "Saved to backend." or "Backend offline — intake not persisted."
- **Contract import** is all-or-nothing with per-item / per-row error lines, validated by `contract-schema.js`.
- **Print:** `@media print` hides chrome/buttons, flattens cards, whitens background.
- **Responsive:** single `≤760px` breakpoint (see tokens).

## State Management
Top-level wizard state: `step` (1–5), `submitted`, `intake_type`, `ideation`, `stakeholders`,
`signoff`, `contracts[]`, `pathdecision`, `comments{1..5}`, `entryMode`, `editingIndex`,
`gateError`, `backendNote`, `draftRestoredAt`. Child components are controlled: each reports
its full object up via an `onchange`/`onadd` callback; the parent seeds them via `value`/`initial`
(read once at mount — re-seed with a changing `resetkey`). Persist the same shape you POST.

## Contract data shape (v1)
`{ name: string, description: string, latency_ms: number > 0, ucr: number in [0,1] }`.
Import accepts a bare object, a bare array, or `{schema_version, contracts:[…]}`; older
versions migrate forward. Use `contract-schema.js` (`validate`, `migrate`, `parseAny`) directly.

## Assets
- `delllogo.png` — Dell Technologies wordmark, 182×28 PNG. Replace with your own licensed
  brand asset; do not ship Dell branding unless you are authorized to.

## Files (in `design_files/`)
- `Agent Intake.dc.html` — the top-level wizard (structure, tokens, flow, state — start here).
- `IdeationCanvas.dc.html`, `StakeholderMatrix.dc.html`, `ExecSignoff.dc.html`,
  `PathDecision.dc.html`, `CommentsPanel.dc.html` — step bodies.
- `ContractManualEntry.dc.html`, `ContractJsonImport.dc.html`, `ContractCsvImport.dc.html`,
  `ContractExport.dc.html` — the step-4 contract widgets.
- `ChatAssistant.dc.html` — optional AI assistant panel.
- `Intake Dashboard.dc.html`, `Intake Analytics.dc.html`, `Widget Explorer.dc.html` — supporting screens.
- `contract-schema.js` — **portable** validation + versioned migration (reuse directly).
- `widget-registry.js` — **portable** catalog of the widgets with props + usage notes.
- `delllogo.png` — brand asset.
- `support.js` — the prototype runtime (reference only; do **not** port to your app).

## The Look-and-Feel Skill
`dell-support-style.skill.md` is a self-contained **agent skill**: drop it into a Claude Code
project's skills (or `.claude/`) and any agent can regenerate new screens in this exact Dell
Support style — it carries the full token set, component recipes, and rules distilled from
these prototypes. Point Claude Code at it when you build screens beyond the five documented here.
