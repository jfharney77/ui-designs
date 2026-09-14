# Agent Intake AI routes

Served by the intake service (`backend/`, port 8500) under `/api/ai/*`; code in
`backend/ai/`. Formerly the standalone `ai-backend` service on port 8600.
Implements five specs from `recommendations/`:
`intake-chat-assistant`, `contract-autogeneration`, `similar-intake-search`,
`intake-risk-scoring`, `path-recommendation-engine`.

## Run

```bash
backend/run.sh     # the AI routes come up with the rest of the service
```

## Providers

Every endpoint always works: with no model configured the service answers from
deterministic stubs (`source: "stub"`). When a model is available the chat,
contract-suggestion, risk, and path endpoints upgrade to real calls
(`source: "model"`), and any model failure falls back to the stub. Selection
is via `AI_PROVIDER` (loaded from `backend/.env`, see `backend/.env.example`;
`ai-backend/.env` is still read if present):

| `AI_PROVIDER` | Behavior |
| --- | --- |
| `auto` (default) | Anthropic if `ANTHROPIC_API_KEY` is set, else Ollama if reachable, else stubs |
| `anthropic` | `claude-sonnet-5` for chat/suggest/path, `claude-haiku-4-5-20251001` for extra risk flags |
| `ollama` | local Ollama server: `OLLAMA_BASE_URL` (default `http://localhost:11434`), `OLLAMA_MODEL` (default `qwen2.5:latest`) |
| `stub` | deterministic stubs only; never touches the network |

On WSL, Ollama on the Windows host is NOT reachable via `localhost` — set
`OLLAMA_BASE_URL` to the gateway IP (`ip route show default | awk '{print $3; exit}'`).
Reachability is probed via `GET /api/version` and cached for 60 s, so the
service starts and answers instantly when offline. Risk-rule scoring is always
deterministic; the model only adds flags on top.

## Endpoints (all JSON; CORS open to localhost)

| Endpoint | Request | Response |
| --- | --- | --- |
| `POST /api/ai/chat` | `{messages: [{role, content}], intake_context}` | `{reply, draft: {problem_statement, opportunity, agent_rationale} \| null, source}` |
| `POST /api/ai/contracts/suggest` | `{description}` | `{contracts: [{name, description, latency_ms, ucr}], rationale, source}` |
| `POST /api/ai/similar` | `{text}` | `{matches: [{id, title, score, snippet}], source}` |
| `POST /api/ai/risk` | `{intake}` | `{score: 0-100, flags: [{severity, code, message}], source}` |
| `POST /api/ai/path` | `{intake}` | `{recommendation: build\|buy\|extend\|pilot, rationale, confidence, source}` |
| `GET /api/ai/health` | — | `{status, model_available, provider}` |

Similar-intake search reads stored intakes in-process from the service's
SQLite store and ranks them with local TF-IDF; an empty store returns an
empty match list. Suggested contracts are validated server-side
against the v1 contract schema (non-empty name/description, latency_ms > 0,
ucr in [0,1]) before being returned.

The React wizard does not call these routes yet. The design prototype
`agent-intake/design_reference/ChatAssistant.dc.html` still points at the old
port 8600 and is kept as spec only.
