# ui-designs — project notes

Design/prototype repo for the **Agent Intake** app (a 5-step human-in-the-loop
wizard: Ideate → Assess & Align → Exec Sign-off → Spec Design → Path Decision).
Frontend is static Claude Design Components (`.dc.html`) under `agent-intake/`,
mirrored in Claude Design project `7225a50c-126e-4384-aee1-eedc6952c082`. Two
additive FastAPI services: `backend/` (port 8500) and `ai-backend/` (port 8600).

Conventions: Dell Support styling (flat white, Dell blue `#0672CB`, gray
`#D2D2D2` borders, Roboto, 2–4px radii; no eyebrows, numbering, divider lines,
highlighted text/pills, serif fonts, or icons). `.dc.html` files need `./support.js`;
`dc-import` children only load over HTTP, not `file://`. Page-level button classes
are `wzBtn*` (child helmet styles clobber generic names like `.btn`). Runtime gap
atomics stop at `gap24` — define larger gaps yourself.

## ⏭ NEXT SESSION — implement / review the recommendations

`recommendations/` holds **40 feature specs** (one idea each). A first fan-out
implementation already exists across `agent-intake/`, `backend/`, and `ai-backend/`,
but it was built fast by parallel subagents — the task now is a **proper
implementation + verification + hardening pass**: run each surface end-to-end,
confirm it matches its spec, fix gaps, and tighten anything the quick pass left
rough. Work through them by group (specs are the source of truth in `recommendations/*.md`):

- **Wizard step content** — ideation-canvas, intake-type-templates, stakeholder-alignment-matrix, exec-signoff-approvals, approval-delegation, path-decision-matrix, step-summary-review, intake-review-comments
- **Agent contracts (Step 4)** — contract-templates-library, contract-csv-bulk-import, contract-edit-in-place, contract-schema-versioning, contract-export-download, contract-sla-calculator
- **Persistence / backend / governance** — intake-backend-api, auth-and-roles, intake-status-workflow, intake-timeline-audit-log, submission-notifications, scheduled-reminders, intake-drafts-persistence, unsaved-changes-warning
- **Reporting & discovery** — intake-dashboard, intake-analytics-charts, intake-comparison-view, intake-archive-search, intake-pdf-export
- **AI-assisted (backend proxy, human approves)** — intake-chat-assistant, contract-autogeneration, similar-intake-search, intake-risk-scoring, path-recommendation-engine
- **Widget Explorer platform** — widget-gallery-previews, widget-docs-panel, widget-props-playground, widget-chat-search, widget-scaffold-cli
- **Wizard UX polish** — wizard-keyboard-navigation, responsive-mobile-layout, accessibility-aria-pass

To run locally: `cd agent-intake && python3 -m http.server 8000`; `backend/run.sh`
and `ai-backend/run.sh` for the services (both work without an API key — ai-backend
falls back to deterministic stubs unless `ANTHROPIC_API_KEY` is set).
