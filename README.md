# Agent Intake

A five-step, human-in-the-loop wizard that takes an AI-agent proposal from raw
idea to a committed delivery path, styled after Dell Technologies Support:

1. **Ideate** — capture the raw idea (problem, opportunity, why an agent)
2. **Assess & Align** — stakeholder roster and readiness; blockers gate progress
3. **Exec Sign-off** — recorded approval decisions (needs at least one approval, zero rejections)
4. **Spec Design** — one or more agent contracts (name, description, latency_ms, ucr)
5. **Path Decision** — score build / buy / extend / pilot, pick one, submit

## Canonical copy

This repo is the canonical Agent Intake. `/home/john/fable5/intake` is an older
copy of the same wizard built from the same design handoff; its original handoff
(`_source/`: the `.pptx`, the `.zip`, and the unpacked files) now lives in
`agent-intake/_source/`, and its start scripts were already identical to
`agent-intake/`'s. Retiring `intake` to a pointer, and porting the work done
there since the copy (server-side gates, server drafts, import validation, and
their tests), is listed in `DEFERRED_ACTIONS.md`. Do not add features to `intake`.

## Target

One React frontend and one backend:

- **Frontend:** `agent-intake/frontend/` (React + Vite, port 5173). The
  `.dc.html` files in `agent-intake/design_reference/` are the spec it was built
  from. They are not an app.
- **Backend:** `backend/` (FastAPI + SQLite, port 8500). It absorbed the other
  two services: the wizard's JSON-file submission store
  (`agent-intake/backend/`, also port 8500) and the AI service (`ai-backend/`,
  port 8600, now `backend/ai/` under `/api/ai/*`).

The superseded directories still exist on disk until their removal is approved.
See `DEFERRED_ACTIONS.md`. Nothing runs from them.

## Layout and architecture

```
agent-intake/
  frontend/           React + Vite wizard (port 5173)
  design_reference/   original .dc.html prototypes + assets (spec, not shipped)
  start_all.sh        starts backend/ (8500) + frontend (5173)
backend/              FastAPI + SQLite intake service (port 8500): submissions,
                      auth/roles, status workflow, audit log, notifications,
                      reminders, print view, and AI routes (ai/, /api/ai/*)
recommendations/      40 one-page feature specs; ROADMAP.md orders them
```

```
Vite frontend (5173) ──/api/intakes──> backend (8500) ──> SQLite
                                         └──/api/ai/*──> Ollama or Anthropic, else stubs
```

## Migration

Where each screen and endpoint came from, and where it lives now.

| Screen / endpoint | Old home | New home | Done |
|---|---|---|---|
| Wizard shell, step tracker, gating | `design_reference/Agent Intake.dc.html` | `frontend/src/App.jsx` | yes |
| Ideation canvas | `design_reference/IdeationCanvas.dc.html` | `frontend/src/components/IdeationCanvas.jsx` | yes |
| Stakeholder matrix | `design_reference/StakeholderMatrix.dc.html` | `frontend/src/components/StakeholderMatrix.jsx` | yes |
| Exec sign-off | `design_reference/ExecSignoff.dc.html` | `frontend/src/components/ExecSignoff.jsx` | yes |
| Path decision | `design_reference/PathDecision.dc.html` | `frontend/src/components/PathDecision.jsx` | yes |
| Step comments | `design_reference/CommentsPanel.dc.html` | `frontend/src/components/CommentsPanel.jsx` | yes |
| Contract manual entry | `design_reference/ContractManualEntry.dc.html` | `frontend/src/components/ContractManualEntry.jsx` | yes |
| Contract JSON import | `design_reference/ContractJsonImport.dc.html` | `frontend/src/components/ContractJsonImport.jsx` | yes |
| Contract CSV import | `design_reference/ContractCsvImport.dc.html` | `frontend/src/components/ContractCsvImport.jsx` | yes |
| Contract export | `design_reference/ContractExport.dc.html` | `frontend/src/components/ContractExport.jsx` | yes |
| Contract schema validation | `design_reference/contract-schema.js` | `frontend/src/lib/contractSchema.js` | yes |
| Chat assistant panel | `design_reference/ChatAssistant.dc.html` | not built in React | no |
| Intake dashboard | `design_reference/Intake Dashboard.dc.html` | not built in React | no |
| Intake analytics | `design_reference/Intake Analytics.dc.html` | not built in React | no |
| Widget explorer + `new-widget.py` | `design_reference/` | not built in React | no |
| `GET/POST /api/intakes`, `GET /api/intakes/{id}`, `GET /api/health` | `agent-intake/backend/main.py` (JSON file) | `backend/main.py` (SQLite, full payload kept) | yes |
| Auth, status workflow, audit, notifications, reminders, print | `backend/` | `backend/` (unchanged) | yes |
| `/api/ai/chat`, `/contracts/suggest`, `/similar`, `/risk`, `/path`, `/health` | `ai-backend/main.py` (port 8600) | `backend/ai/routes.py` (port 8500) | yes |
| Similar-search corpus | HTTP `GET :8500/api/intakes` | in-process `db.list_intakes` | yes |

The four "no" rows are screens that were never ported. They are roadmap items
(`intake-dashboard`, `intake-analytics-charts`, `intake-chat-assistant`,
`widget-*`), not unfinished migrations, so their prototypes stay in
`design_reference/` as spec.

## Run

```bash
cd agent-intake
./start_all.sh      # backend (8500) + frontend (5173); first run creates backend/.venv and installs npm deps
./stop_all.sh
```

Backend alone: `backend/run.sh`.

Original static prototypes: `cd agent-intake/design_reference && python3 -m http.server 8000`
(the `.dc.html` files need `./support.js` and only work over HTTP, not `file://`).

### AI providers

The `/api/ai/*` routes answer from deterministic stubs by default, so everything
works offline. To get real model responses, either:

- **Ollama** (workspace convention): set `OLLAMA_BASE_URL` in `backend/.env`
  (see `backend/.env.example`). On WSL use the Windows-host gateway IP, not localhost:
  `ip route show default | awk '{print $3; exit}'`. Default model
  `qwen2.5:latest`, override with `OLLAMA_MODEL`.
- **Anthropic**: export `ANTHROPIC_API_KEY`.

`AI_PROVIDER=auto|anthropic|ollama|stub` picks explicitly; `auto` prefers
Anthropic, then Ollama, then stubs. Responses carry `source: "stub" | "model"`
and `GET /api/ai/health` reports the active provider. Any model failure falls
back to the stub answer.

## Status: real vs stubbed

Real and working:

- Wizard frontend: all five steps, with every gate decided by the backend
  (`backend/gates.py`, via `POST /api/intakes/check`), localStorage drafts,
  JSON/CSV contract import with versioned schema validation, submit to port 8500
- `backend`: SQLite persistence of the full wizard payload, JWT auth with three
  seeded roles, status workflow with role gates, audit trail, print view,
  notification queue with retry/backoff, scheduled reminders (dev-grade: sha256
  passwords, DEV_MODE default on)
- AI routes: all five endpoints, TF-IDF similar-intake search, rule-based
  risk scoring, real LLM calls via Ollama or Anthropic

Stubbed or dev-grade:

- AI answers are deterministic stubs whenever no model is reachable
  (chat is a fixed three-question interview; contract suggestion and path
  recommendation are keyword heuristics)
- The React wizard does not call the AI routes yet
- `backend` email notifications only log; webhooks are real (HMAC-signed)
- No production auth: DEV_MODE writes act as a built-in admin

## Styling

Dell Support tokens (colors, font stack, radii, gap scale) live in
`agent-intake/frontend/src/tokens.css`. `npm run lint:design` in
`agent-intake/frontend` fails on raw colors outside that file, radii outside
0/2-4px/tokens, serif stacks, eyebrows, step numbering, dividers, highlights,
pills, icons, generic `.btn` classes, inline gaps, and undefined `gapN` classes.
`npm run test:lint` checks the lint itself. CI (`.github/workflows/ci.yml`) runs
both, plus the backend tests and the frontend build.

## Tests

```bash
pip install -r requirements-dev.txt   # pytest + httpx (+ backend deps)
python3 -m pytest                     # backend suite, offline
```

The suite lives in `backend/tests/` (see `pytest.ini`). It is hermetic: it uses
a throwaway `INTAKE_DB`, forces `AI_PROVIDER=stub` for the AI routes, and
includes stub-fallback tests that simulate a failing model. One optional
integration test hits a live Ollama server:

```bash
RUN_OLLAMA_TESTS=1 python3 -m pytest backend/tests/test_ai.py
```

## Roadmap

`recommendations/` holds 40 one-page feature specs, each marked `next`, `later`,
`shipped`, or `dropped`, with its dependencies and what is built so far.
[`ROADMAP.md`](ROADMAP.md) lists the five `next` items in dependency order.
