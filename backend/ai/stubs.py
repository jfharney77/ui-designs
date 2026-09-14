"""Deterministic implementations used when ANTHROPIC_API_KEY is absent
(or a model call fails). Every endpoint works without a key."""

import re

from .schemas import ChatResponse, Contract, PathResponse, RiskFlag, RiskResponse, StepDraft, SuggestResponse

INTERVIEW_QUESTIONS = [
    "What problem does this agent solve, and for whom?",
    "What makes an agent the right shape for this, rather than a script or a form?",
    "What would success look like in the first three months?",
]


def _user_texts(messages) -> list[str]:
    return [m.content.strip() for m in messages if m.role == "user" and m.content.strip()]


def chat(messages, intake_context) -> ChatResponse:
    answers = _user_texts(messages)
    if len(answers) < len(INTERVIEW_QUESTIONS):
        return ChatResponse(reply=INTERVIEW_QUESTIONS[len(answers)], draft=None, source="stub")
    problem = answers[0]
    rationale = answers[1] if len(answers) > 1 else ""
    outcome = answers[2] if len(answers) > 2 else ""
    draft = StepDraft(
        problem_statement=problem,
        opportunity=outcome or "Reduce manual effort in the described workflow.",
        agent_rationale=rationale or "The task requires multi-step judgment an agent can carry out.",
    )
    return ChatResponse(
        reply="Here is a draft based on your answers. Accept it into the form and edit freely.",
        draft=draft,
        source="stub",
    )


_STOPWORDS = {"a", "an", "and", "for", "of", "the", "to", "that", "this", "with", "in", "on", "we", "our", "is", "it"}


def suggest_contracts(description: str) -> SuggestResponse:
    words = [w for w in re.findall(r"[A-Za-z]+", description) if w.lower() not in _STOPWORDS]
    stem = " ".join(w.capitalize() for w in words[:2]) or "Proposed"
    first_sentence = re.split(r"(?<=[.!?])\s", description.strip())[0][:200] or "Agent derived from the intake description."
    contract = Contract(
        name=f"{stem} Agent",
        description=first_sentence,
        latency_ms=2000,
        ucr=0.9,
    )
    return SuggestResponse(
        contracts=[contract],
        rationale="Stub draft: conservative defaults (latency_ms 2000, ucr 0.9); refine against real workload data.",
        source="stub",
    )


def risk_rules(intake: dict) -> RiskResponse:
    flags: list[RiskFlag] = []
    contracts = intake.get("contracts") or []
    for c in contracts:
        if not isinstance(c, dict):
            continue
        name = str(c.get("name") or "unnamed contract")
        ucr = c.get("ucr")
        latency = c.get("latency_ms")
        if isinstance(ucr, (int, float)) and ucr >= 0.99:
            flags.append(RiskFlag(severity="high", code="AGGRESSIVE_UCR",
                                  message=f"{name}: ucr {ucr} is at or above 0.99, which is rarely achievable."))
        if isinstance(ucr, (int, float)) and isinstance(latency, (int, float)) and latency < 200 and ucr >= 0.95:
            flags.append(RiskFlag(severity="high", code="FAST_AND_RELIABLE",
                                  message=f"{name}: latency under 200 ms combined with ucr {ucr} is an aggressive pairing."))
        if isinstance(latency, (int, float)) and 0 < latency < 50:
            flags.append(RiskFlag(severity="caution", code="VERY_LOW_LATENCY",
                                  message=f"{name}: latency_ms {latency} leaves little room for any model call."))
        if not str(c.get("description") or "").strip():
            flags.append(RiskFlag(severity="caution", code="MISSING_DESCRIPTION",
                                  message=f"{name}: contract has no description."))
    if not contracts:
        flags.append(RiskFlag(severity="note", code="NO_CONTRACTS",
                              message="No agent contracts defined yet; risk cannot be assessed against guarantees."))
    for field, label in (("ideate", "Ideate"), ("assess", "Assess & Align")):
        if not str(intake.get(field) or "").strip():
            flags.append(RiskFlag(severity="note", code="MISSING_STEP_TEXT",
                                  message=f"{label} step has no content; reviewers lack context."))
    weights = {"note": 5, "caution": 15, "high": 30}
    score = min(100, sum(weights[f.severity] for f in flags))
    return RiskResponse(score=score, flags=flags, source="stub")


_PATH_KEYWORDS = [
    ("extend", ["existing", "extend", "current system", "already have", "add to"]),
    ("buy", ["vendor", "buy", "purchase", "off the shelf", "third party", "saas"]),
    ("pilot", ["pilot", "experiment", "prototype", "uncertain", "explore", "trial"]),
]


def recommend_path(intake: dict) -> PathResponse:
    text = " ".join(str(intake.get(k) or "") for k in ("ideate", "assess", "description")).lower()
    for path, keywords in _PATH_KEYWORDS:
        if any(k in text for k in keywords):
            return PathResponse(
                recommendation=path,
                rationale=f"Stub heuristic: the intake text mentions terms associated with the '{path}' path.",
                confidence=0.5,
                source="stub",
            )
    return PathResponse(
        recommendation="build",
        rationale="Stub heuristic: no signals for extending, buying, or piloting were found, so building new is the default.",
        confidence=0.4,
        source="stub",
    )
