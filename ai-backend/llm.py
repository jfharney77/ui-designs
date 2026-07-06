"""Optional Anthropic layer. Used only when ANTHROPIC_API_KEY is set;
any failure falls back to the deterministic stubs so the service never
depends on the key or the network."""

import json
import os
import re
from typing import Optional

DRAFT_MODEL = "claude-sonnet-5"
RISK_MODEL = "claude-haiku-4-5-20251001"

_client = None


def available() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def _get_client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic()
    return _client


def _text(model: str, system: str, messages: list[dict], max_tokens: int = 1024) -> str:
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
    return _json_block(_text(DRAFT_MODEL, SUGGEST_SYSTEM, [{"role": "user", "content": description[:6000]}]))


RISK_SYSTEM = (
    "Review this agent-intake record for feasibility concerns (vague success criteria, unstated "
    "dependencies, scope larger than one agent). Reply with ONLY json: "
    '{"flags": [{"severity": "note"|"caution"|"high", "code": "MODEL_FEASIBILITY", "message": "..."}]} '
    "with at most 3 flags. Empty list if no concerns."
)


def risk_flags(intake: dict) -> Optional[dict]:
    return _json_block(_text(RISK_MODEL, RISK_SYSTEM, [{"role": "user", "content": json.dumps(intake)[:6000]}]))


PATH_SYSTEM = (
    "Choose exactly one delivery path for this agent intake from: build, buy, extend, pilot. "
    'Reply with ONLY json: {"recommendation": "...", "rationale": "3-5 sentences", "confidence": 0..1}.'
)


def recommend_path(intake: dict) -> Optional[dict]:
    return _json_block(_text(DRAFT_MODEL, PATH_SYSTEM, [{"role": "user", "content": json.dumps(intake)[:6000]}]))
