# Agent Intake AI service

One FastAPI app (port 8600) implementing five specs from `recommendations/`:
`intake-chat-assistant`, `contract-autogeneration`, `similar-intake-search`,
`intake-risk-scoring`, `path-recommendation-engine`.

## Run

```bash
./run.sh
```

Creates `.venv` on first run and starts uvicorn on http://127.0.0.1:8600.

Without `ANTHROPIC_API_KEY` every endpoint still works using deterministic
stubs; responses carry `source: "stub"`. With the key set, chat, contract
suggestion, and path recommendation use `claude-sonnet-5`, risk review adds
`claude-haiku-4-5-20251001` flags on top of the always-on deterministic rules,
and responses carry `source: "model"`. Any model failure falls back to the stub.

## Endpoints (all JSON; CORS open to localhost)

| Endpoint | Request | Response |
| --- | --- | --- |
| `POST /api/ai/chat` | `{messages: [{role, content}], intake_context}` | `{reply, draft: {problem_statement, opportunity, agent_rationale} \| null, source}` |
| `POST /api/ai/contracts/suggest` | `{description}` | `{contracts: [{name, description, latency_ms, ucr}], rationale, source}` |
| `POST /api/ai/similar` | `{text}` | `{matches: [{id, title, score, snippet}], source}` |
| `POST /api/ai/risk` | `{intake}` | `{score: 0-100, flags: [{severity, code, message}], source}` |
| `POST /api/ai/path` | `{intake}` | `{recommendation: build\|buy\|extend\|pilot, rationale, confidence, source}` |
| `GET /api/ai/health` | — | `{status, model_available}` |

Similar-intake search indexes `GET http://localhost:8500/api/intakes`
(the core intake backend) with local TF-IDF; with no backend running it
returns an empty match list. Suggested contracts are validated server-side
against the v1 contract schema (non-empty name/description, latency_ms > 0,
ucr in [0,1]) before being returned.

The frontend widget `agent-intake/ChatAssistant.dc.html` talks to
`/api/ai/chat` and shows an offline notice when this service is not running.
