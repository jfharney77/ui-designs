"""Optional model layer with two real providers and a stub fallback.

Provider selection is controlled by the AI_PROVIDER env var:

  auto       (default) Anthropic if ANTHROPIC_API_KEY is set, else a local
             Ollama server if one is reachable at OLLAMA_BASE_URL, else stubs.
  anthropic  Anthropic only (stubs if no ANTHROPIC_API_KEY).
  ollama     Ollama only (stubs if the server is unreachable).
  stub       Deterministic stubs only; never touches the network.

Ollama config: OLLAMA_BASE_URL (default http://localhost:11434 — on WSL point
it at the Windows-host gateway IP), OLLAMA_MODEL (default qwen2.5:latest),
OLLAMA_TIMEOUT_SECONDS (default 120). Reachability is probed via
GET /api/version and cached for 60s so an offline machine never stalls.

Any provider failure falls back to the deterministic stubs (handled in
routes.py), so the service always runs without a key or network."""

import json
import os
import re
import time
import urllib.request
from typing import Optional

DRAFT_MODEL = "claude-sonnet-5"
RISK_MODEL = "claude-haiku-4-5-20251001"
DEFAULT_OLLAMA_MODEL = "qwen2.5:latest"
PROBE_TTL_SECONDS = 60.0

_client = None
_ollama_probe = {"at": -PROBE_TTL_SECONDS, "ok": False}


def _ollama_base_url() -> str:
    return os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def _ollama_model() -> str:
    return os.environ.get("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)


def _ollama_reachable() -> bool:
    """Probe GET /api/version, cached for PROBE_TTL_SECONDS."""
    now = time.monotonic()
    if now - _ollama_probe["at"] < PROBE_TTL_SECONDS:
        return _ollama_probe["ok"]
    ok = False
    try:
        with urllib.request.urlopen(_ollama_base_url() + "/api/version", timeout=2) as resp:
            ok = resp.status == 200
    except Exception:
        ok = False
    _ollama_probe.update(at=now, ok=ok)
    return ok


def provider() -> str:
    """Which backend would answer a model call right now: anthropic | ollama | stub."""
    mode = os.environ.get("AI_PROVIDER", "auto").strip().lower()
    if mode == "stub":
        return "stub"
    if mode == "anthropic":
        return "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "stub"
    if mode == "ollama":
        return "ollama" if _ollama_reachable() else "stub"
    # auto
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    return "ollama" if _ollama_reachable() else "stub"


def available() -> bool:
    return provider() != "stub"


def _get_client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic()
    return _client


def _ollama_text(system: str, messages: list[dict], json_only: bool) -> str:
    payload = {
        "model": _ollama_model(),
        "messages": [{"role": "system", "content": system}, *messages],
        "stream": False,
        "options": {"temperature": 0},
    }
    if json_only:
        payload["format"] = "json"
    req = urllib.request.Request(
        _ollama_base_url() + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    timeout = float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "120"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str((data.get("message") or {}).get("content") or "")


def _text(model: str, system: str, messages: list[dict],
          max_tokens: int = 1024, json_only: bool = False) -> str:
    if provider() == "ollama":
        return _ollama_text(system, messages, json_only)
    resp = _get_client().messages.create(
        model=model, max_tokens=max_tokens, temperature=0,
        system=system, messages=messages,
    )
    return "".join(b.text for b in resp.content if b.type == "text")


def _json_block(raw: str) -> Optional[dict]:
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


CHAT_SYSTEM = (
    "You are an intake assistant for a five-step agent-proposal wizard. Interview the user about "
    "their idea for steps 1 (Ideate) and 2 (Assess & Align): the problem, who has it, and why an "
    "agent is the right shape. Ask ONE question per turn. Once you have enough signal (about three "
    "answers), reply with a short confirmation sentence followed by a fenced json block: "
    '{"problem_statement": ..., "opportunity": ..., "agent_rationale": ...}. '
    "Never include the json block before you have enough information."
)


def chat(messages: list[dict], intake_context: dict) -> tuple[str, Optional[dict]]:
    context_note = f"Current intake context: {json.dumps(intake_context)[:2000]}"
    raw = _text(DRAFT_MODEL, CHAT_SYSTEM + "\n" + context_note,
                [{"role": m["role"], "content": m["content"]} for m in messages] or
                [{"role": "user", "content": "I want to propose an agent."}])
    draft = _json_block(raw)
    reply = re.sub(r"```.*?```", "", raw, flags=re.S).strip() or "Here is a draft."
    return reply, draft


SUGGEST_SYSTEM = (
    "Decompose the proposal below into 1-3 agent contracts. Reply with ONLY a json object: "
    '{"contracts": [{"name", "description", "latency_ms", "ucr"}], "rationale": "..."}. '
    "Guarantees must be conservative: latency_ms >= 1000 unless the text clearly demands less, "
    "ucr <= 0.95. name/description non-empty; ucr in [0,1]."
)


def suggest_contracts(description: str) -> Optional[dict]:
    return _json_block(_text(DRAFT_MODEL, SUGGEST_SYSTEM,
                             [{"role": "user", "content": description[:6000]}], json_only=True))


RISK_SYSTEM = (
    "Review this agent-intake record for feasibility concerns (vague success criteria, unstated "
    "dependencies, scope larger than one agent). Reply with ONLY json: "
    '{"flags": [{"severity": "note"|"caution"|"high", "code": "MODEL_FEASIBILITY", "message": "..."}]} '
    "with at most 3 flags. Empty list if no concerns."
)


def risk_flags(intake: dict) -> Optional[dict]:
    return _json_block(_text(RISK_MODEL, RISK_SYSTEM,
                             [{"role": "user", "content": json.dumps(intake)[:6000]}], json_only=True))


PATH_SYSTEM = (
    "Choose exactly one delivery path for this agent intake from: build, buy, extend, pilot. "
    'Reply with ONLY json: {"recommendation": "...", "rationale": "3-5 sentences", "confidence": 0..1}.'
)


def recommend_path(intake: dict) -> Optional[dict]:
    return _json_block(_text(DRAFT_MODEL, PATH_SYSTEM,
                             [{"role": "user", "content": json.dumps(intake)[:6000]}], json_only=True))
