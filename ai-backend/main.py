"""AI service for the Agent Intake wizard.

Implements five recommendations/ specs as one FastAPI app on port 8600:
chat assistant, contract autogeneration, similar-intake search,
risk scoring, and path recommendation. Works fully offline via
deterministic stubs; with ANTHROPIC_API_KEY or a reachable Ollama
server (OLLAMA_BASE_URL) it upgrades to real model calls — see
llm.py for the AI_PROVIDER selection rules. Responses carry
source: "stub" | "model"."""

import logging
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / ".env")
except ImportError:  # python-dotenv is optional; env vars still work
    pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import llm
import similar
import stubs
from schemas import (ChatRequest, ChatResponse, PathRequest, PathResponse,
                     RiskFlag, RiskRequest, RiskResponse, SimilarMatch,
                     SimilarRequest, SimilarResponse, StepDraft,
                     SuggestRequest, SuggestResponse, validate_contract)

log = logging.getLogger("ai-backend")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

app = FastAPI(title="Agent Intake AI service")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/ai/health")
def health():
    return {"status": "ok", "model_available": llm.available(), "provider": llm.provider()}


@app.post("/api/ai/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if llm.available():
        try:
            reply, draft = llm.chat([m.model_dump() for m in req.messages], req.intake_context)
            return ChatResponse(reply=reply,
                                draft=StepDraft(**draft) if draft else None,
                                source="model")
        except Exception:
            log.exception("model chat failed; falling back to stub")
    return stubs.chat(req.messages, req.intake_context)


@app.post("/api/ai/contracts/suggest", response_model=SuggestResponse)
def suggest(req: SuggestRequest):
    if llm.available():
        try:
            raw = llm.suggest_contracts(req.description)
            if raw:
                contracts = [c for c in (validate_contract(i) for i in raw.get("contracts", [])) if c]
                if contracts:
                    return SuggestResponse(contracts=contracts,
                                           rationale=str(raw.get("rationale") or ""),
                                           source="model")
        except Exception:
            log.exception("model suggest failed; falling back to stub")
    return stubs.suggest_contracts(req.description)


@app.post("/api/ai/similar", response_model=SimilarResponse)
def similar_search(req: SimilarRequest):
    matches = [SimilarMatch(**m) for m in similar.search(req.text)]
    return SimilarResponse(matches=matches, source="stub")


@app.post("/api/ai/risk", response_model=RiskResponse)
def risk(req: RiskRequest):
    result = stubs.risk_rules(req.intake)
    if llm.available():
        try:
            raw = llm.risk_flags(req.intake)
            extra = [RiskFlag(**f) for f in (raw or {}).get("flags", [])
                     if isinstance(f, dict) and f.get("severity") in ("note", "caution", "high")]
            if extra:
                weights = {"note": 5, "caution": 15, "high": 30}
                return RiskResponse(
                    score=min(100, result.score + sum(weights[f.severity] for f in extra)),
                    flags=result.flags + extra,
                    source="model",
                )
        except Exception:
            log.exception("model risk failed; rules-only result returned")
    return result


@app.post("/api/ai/path", response_model=PathResponse)
def path(req: PathRequest):
    if llm.available():
        try:
            raw = llm.recommend_path(req.intake)
            if raw and raw.get("recommendation") in ("build", "buy", "extend", "pilot"):
                return PathResponse(
                    recommendation=raw["recommendation"],
                    rationale=str(raw.get("rationale") or ""),
                    confidence=max(0.0, min(1.0, float(raw.get("confidence") or 0.5))),
                    source="model",
                )
        except Exception:
            log.exception("model path failed; falling back to stub")
    return stubs.recommend_path(req.intake)
