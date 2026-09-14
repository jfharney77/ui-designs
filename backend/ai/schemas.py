from typing import Literal, Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(default_factory=list)
    intake_context: dict = Field(default_factory=dict)


class StepDraft(BaseModel):
    problem_statement: Optional[str] = None
    opportunity: Optional[str] = None
    agent_rationale: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    draft: Optional[StepDraft] = None
    source: Literal["stub", "model"]


class Contract(BaseModel):
    name: str
    description: str
    latency_ms: float
    ucr: float


class SuggestRequest(BaseModel):
    description: str


class SuggestResponse(BaseModel):
    contracts: list[Contract]
    rationale: str
    source: Literal["stub", "model"]


class SimilarRequest(BaseModel):
    text: str


class SimilarMatch(BaseModel):
    id: str
    title: str
    score: float
    snippet: str


class SimilarResponse(BaseModel):
    matches: list[SimilarMatch]
    source: Literal["stub", "model"]


class RiskRequest(BaseModel):
    intake: dict


class RiskFlag(BaseModel):
    severity: Literal["note", "caution", "high"]
    code: str
    message: str


class RiskResponse(BaseModel):
    score: int
    flags: list[RiskFlag]
    source: Literal["stub", "model"]


class PathRequest(BaseModel):
    intake: dict


class PathResponse(BaseModel):
    recommendation: Literal["build", "buy", "extend", "pilot"]
    rationale: str
    confidence: float
    source: Literal["stub", "model"]


def validate_contract(item: dict) -> Optional[Contract]:
    """Contract schema v1: the same rules ContractJsonImport enforces."""
    if not isinstance(item, dict):
        return None
    name = item.get("name")
    description = item.get("description")
    latency = item.get("latency_ms")
    ucr = item.get("ucr")
    if not isinstance(name, str) or not name.strip():
        return None
    if not isinstance(description, str) or not description.strip():
        return None
    if not isinstance(latency, (int, float)) or isinstance(latency, bool) or latency <= 0:
        return None
    if not isinstance(ucr, (int, float)) or isinstance(ucr, bool) or not (0 <= ucr <= 1):
        return None
    return Contract(name=name.strip(), description=description.strip(),
                    latency_ms=float(latency), ucr=float(ucr))
