# Agent Intake

A five-step, human-in-the-loop wizard that takes an AI-agent proposal from raw
idea to a committed delivery path, styled after Dell Technologies Support:

1. **Ideate** — capture the raw idea (problem, opportunity, why an agent)
2. **Assess & Align** — stakeholder roster and readiness; blockers gate progress
3. **Exec Sign-off** — recorded approval decisions (needs at least one approval, zero rejections)
4. **Spec Design** — one or more agent contracts (name, description, latency_ms, ucr)
5. **Path Decision** — score build / buy / extend / pilot, pick one, submit

The repo is mid-rebuild: the original static Claude Design prototypes
(`.dc.html`) are being recreated as a React + Vite app, and the backend surface
exists in two generations (see Status below).

## Layout and architecture

```
agent-intake/
  frontend/           React + Vite wizard (port 5173) — the current app
  backend/            FastAPI submission store, JSON file (port 8500)
  design_reference/   original .dc.html prototypes + assets (spec, not shipped)
backend/              FastAPI + SQLite intake service (port 8500) — fuller,
                      older generation: auth/roles, status workflow, audit log,
                      notifications, reminders, print view
ai-backend/           FastAPI AI service (port 8600): chat assistant, contract
                      autogeneration, similar-intake search, risk scoring,
                      path recommendation; Ollama/Anthropic with stub fallback
recommendations/      ~40 one-page feature specs (the roadmap)
```

```
Vite frontend (5173) ──POST /api/intakes──> agent-intake/backend (8500)
        │
        └──/api/ai/*──> ai-backend (8600) ──> Ollama or Anthropic, else stubs
                              └──GET /api/intakes (8500) for similar-search corpus
```

Both `agent-intake/backend/` and `backend/` bind port 8500 — run one at a
time. The wizard only needs the simple JSON-file one; the SQLite service is
the richer implementation of the persistence/governance specs and is the
intended direction for a merged backend.

## Run

Wizard app (frontend 5173 + submission backend 8500):

```bash
cd agent-intake
./start_all.sh      # first run creates backend/.venv and installs npm deps
./stop_all.sh
```

AI service (8600):

```bash
ai-backend/run.sh
```

Older SQLite intake service (8500, instead of the wizard backend):

```bash
backend/run.sh
```

Original static prototypes: `cd agent-intake/design_reference && python3 -m http.server 8000`
(the `.dc.html` files need `./support.js` and only work over HTTP, not `file://`).

Each piece runs standalone; every service degrades gracefully when the others
are down.

### AI providers

`ai-backend` answers from deterministic stubs by default, so everything works
offline. To get real model responses, either:

- **Ollama** (workspace convention): set `OLLAMA_BASE_URL` in `ai-backend/.env`
  (see `.env.example`). On WSL use the Windows-host gateway IP, not localhost:
  `ip route show default | awk '{print $3; exit}'`. Default model
  `qwen2.5:latest`, override with `OLLAMA_MODEL`.
- **Anthropic**: export `ANTHROPIC_API_KEY`.

`AI_PROVIDER=auto|anthropic|ollama|stub` picks explicitly; `auto` prefers
Anthropic, then Ollama, then stubs. Responses carry `source: "stub" | "model"`
and `GET /api/ai/health` reports the active provider. Any model failure falls
back to the stub answer.

## Status: real vs stubbed

Real and working:

- Wizard frontend: all five gated steps, localStorage drafts, JSON/CSV
  contract import with versioned schema validation, submit to port 8500
- `agent-intake/backend`: submission persistence (JSON file), validation
- `backend`: SQLite persistence, JWT auth with three seeded roles, status
  workflow with role gates, audit trail, print view, notification queue with
  retry/backoff, scheduled reminders (dev-grade: sha256 passwords, DEV_MODE
  default on)
- `ai-backend`: all five endpoints, TF-IDF similar-intake search, rule-based
  risk scoring, real LLM calls via Ollama or Anthropic

Stubbed or dev-grade:

- `ai-backend` answers are deterministic stubs whenever no model is reachable
  (chat is a fixed three-question interview; contract suggestion and path
  recommendation are keyword heuristics)
- similar-intake search indexes the port-8500 corpus only; returns empty when
  that service is down
- `backend` email notifications only log; webhooks are real (HMAC-signed)
- No production auth: DEV_MODE writes act as a built-in admin

## Tests

```bash
pip install -r requirements-dev.txt   # pytest + httpx (+ service deps)
python3 -m pytest                     # runs all three suites, offline, ~26 tests
```

Suites live in `ai-backend/tests/`, `backend/tests/`, and
`agent-intake/backend/tests/` (see `pytest.ini`). They are hermetic: the AI
suite forces `AI_PROVIDER=stub` and includes stub-fallback tests that simulate
a failing model; the SQLite suite uses a throwaway `INTAKE_DB`. One optional
integration test hits a live Ollama server:

```bash
RUN_OLLAMA_TESTS=1 python3 -m pytest ai-backend/tests
```

## Roadmap

`recommendations/` holds ~40 one-page feature specs, grouped in
`CLAUDE.md`: wizard step content, contract tooling, persistence/governance,
reporting and discovery, AI assistance, the widget-explorer platform, and UX
polish. A fast first pass of many of them exists across the three services;
the next phase is verification and hardening against each spec, plus merging
the two port-8500 backends into one. Do not treat the specs as done until the
end-to-end behavior matches the spec text.
