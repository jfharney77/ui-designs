# Agent Intake AI service

One FastAPI app (port 8600) implementing five specs from `recommendations/`:
`intake-chat-assistant`, `contract-autogeneration`, `similar-intake-search`,
`intake-risk-scoring`, `path-recommendation-engine`.

## Run

```bash
./run.sh
```

Creates `.venv` on first run and starts uvicorn on http://127.0.0.1:8600.

## Providers

Every endpoint always works: with no model configured the service answers from
deterministic stubs (`source: "stub"`). When a model is available the chat,
contract-suggestion, risk, and path endpoints upgrade to real calls
(`source: "model"`), and any model failure falls back to the stub. Selection
is via `AI_PROVIDER` (loaded from `.env`, see `.env.example`):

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

Similar-intake search indexes `GET http://localhost:8500/api/intakes`
(the core intake backend) with local TF-IDF; with no backend running it
returns an empty match list. Suggested contracts are validated server-side
against the v1 contract schema (non-empty name/description, latency_ms > 0,
ucr in [0,1]) before being returned.

The frontend widget `agent-intake/ChatAssistant.dc.html` talks to
`/api/ai/chat` and shows an offline notice when this service is not running.
