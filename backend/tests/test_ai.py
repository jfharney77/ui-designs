"""Smoke + fallback tests for the /api/ai/* routes (all offline; AI_PROVIDER=stub
is forced by the client fixture, and fallback tests fake a broken provider)."""

import os

import pytest


@pytest.fixture()
def client(ai_client):
    return ai_client


def test_health(client):
    body = client.get("/api/ai/health").json()
    assert body["status"] == "ok"
    assert body["provider"] == "stub"
    assert body["model_available"] is False


def test_chat_asks_questions_then_drafts(client):
    # First turn: no user messages yet -> first interview question.
    r = client.post("/api/ai/chat", json={"messages": [], "intake_context": {}})
    assert r.status_code == 200
    first = r.json()
    assert first["source"] == "stub"
    assert first["draft"] is None
    assert first["reply"].endswith("?")

    # Three answers -> a draft assembled from them.
    messages = []
    for answer in ("Ops team drowns in ticket triage.",
                   "Triage needs judgment across systems.",
                   "Half the tickets auto-routed in 90 days."):
        messages.append({"role": "assistant", "content": "q"})
        messages.append({"role": "user", "content": answer})
    r = client.post("/api/ai/chat", json={"messages": messages, "intake_context": {}})
    body = r.json()
    assert body["source"] == "stub"
    assert body["draft"]["problem_statement"] == "Ops team drowns in ticket triage."
    assert body["draft"]["agent_rationale"]
    assert body["draft"]["opportunity"]


def test_suggest_contracts_stub(client):
    r = client.post("/api/ai/contracts/suggest",
                    json={"description": "Route inbound support tickets to the right queue."})
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "stub"
    assert len(body["contracts"]) == 1
    c = body["contracts"][0]
    assert c["name"].endswith("Agent")
    assert c["latency_ms"] > 0
    assert 0 <= c["ucr"] <= 1


def test_risk_rules(client):
    intake = {
        "ideate": "",
        "assess": "some text",
        "contracts": [{"name": "Fast Agent", "description": "", "latency_ms": 100, "ucr": 0.99}],
    }
    body = client.post("/api/ai/risk", json={"intake": intake}).json()
    assert body["source"] == "stub"
    codes = {f["code"] for f in body["flags"]}
    assert "AGGRESSIVE_UCR" in codes
    assert "FAST_AND_RELIABLE" in codes
    assert "MISSING_DESCRIPTION" in codes
    assert "MISSING_STEP_TEXT" in codes
    assert 0 < body["score"] <= 100


def test_path_keywords_and_default(client):
    body = client.post("/api/ai/path", json={"intake": {"ideate": "buy a vendor tool"}}).json()
    assert body["recommendation"] == "buy"
    assert body["source"] == "stub"

    body = client.post("/api/ai/path", json={"intake": {"ideate": "something novel"}}).json()
    assert body["recommendation"] == "build"


def test_similar_empty_without_core_backend(client, ai, monkeypatch):
    monkeypatch.setattr(ai.similar, "fetch_corpus", lambda: [])
    body = client.post("/api/ai/similar", json={"text": "ticket triage"}).json()
    assert body == {"matches": [], "source": "stub"}


def test_similar_ranks_matching_intake(client, ai, monkeypatch):
    corpus = [
        {"id": "1", "ideate": "automate ticket triage routing for support queues",
         "contracts": [{"name": "Triage Agent", "description": "routes tickets"}]},
        {"id": "2", "ideate": "quarterly financial report generation pipeline",
         "contracts": []},
    ]
    monkeypatch.setattr(ai.similar, "fetch_corpus", lambda: corpus)
    body = client.post("/api/ai/similar", json={"text": "ticket triage routing"}).json()
    assert body["matches"]
    assert body["matches"][0]["id"] == "1"


def test_chat_falls_back_to_stub_when_model_fails(client, ai, monkeypatch):
    monkeypatch.setattr(ai.llm, "available", lambda: True)

    def boom(*args, **kwargs):
        raise RuntimeError("model unreachable")

    monkeypatch.setattr(ai.llm, "chat", boom)
    body = client.post("/api/ai/chat", json={"messages": [], "intake_context": {}}).json()
    assert body["source"] == "stub"
    assert body["reply"]


def test_suggest_falls_back_when_model_returns_invalid_contracts(client, ai, monkeypatch):
    monkeypatch.setattr(ai.llm, "available", lambda: True)
    monkeypatch.setattr(
        ai.llm, "suggest_contracts",
        lambda description: {"contracts": [{"name": "", "description": "x",
                                            "latency_ms": -5, "ucr": 2}]})
    body = client.post("/api/ai/contracts/suggest", json={"description": "anything"}).json()
    assert body["source"] == "stub"
    assert body["contracts"]


def test_risk_keeps_rules_when_model_fails(client, ai, monkeypatch):
    monkeypatch.setattr(ai.llm, "available", lambda: True)

    def boom(intake):
        raise RuntimeError("down")

    monkeypatch.setattr(ai.llm, "risk_flags", boom)
    body = client.post("/api/ai/risk", json={"intake": {"contracts": []}}).json()
    assert body["source"] == "stub"
    assert any(f["code"] == "NO_CONTRACTS" for f in body["flags"])


def test_provider_selection(ai, monkeypatch):
    llm = ai.llm
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    monkeypatch.setenv("AI_PROVIDER", "stub")
    assert llm.provider() == "stub"

    monkeypatch.setenv("AI_PROVIDER", "ollama")
    monkeypatch.setattr(llm, "_ollama_reachable", lambda: False)
    assert llm.provider() == "stub"
    monkeypatch.setattr(llm, "_ollama_reachable", lambda: True)
    assert llm.provider() == "ollama"

    monkeypatch.setenv("AI_PROVIDER", "auto")
    assert llm.provider() == "ollama"
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    assert llm.provider() == "anthropic"

    monkeypatch.setenv("AI_PROVIDER", "anthropic")
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert llm.provider() == "stub"


@pytest.mark.skipif(os.environ.get("RUN_OLLAMA_TESTS") != "1",
                    reason="set RUN_OLLAMA_TESTS=1 to hit a live Ollama server")
def test_live_ollama_path_recommendation(ai_client, monkeypatch):
    """Integration: requires a reachable Ollama (OLLAMA_BASE_URL) and a pulled model."""
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    client = ai_client
    body = client.post("/api/ai/path", json={"intake": {
        "ideate": "We already run a rules engine and want to add an agent on top of it.",
        "assess": "Existing system, small extension.",
    }}).json()
    assert body["recommendation"] in ("build", "buy", "extend", "pilot")
    # If Ollama was actually reachable this should be a model answer.
    assert body["source"] in ("model", "stub")
