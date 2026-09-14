"""Local TF-IDF similarity over intakes persisted by this service's SQLite
store (read in-process). No external embedding API."""

import math
import re
from collections import Counter

import db

CORPUS_LIMIT = 500


def _tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2]


def _doc_text(intake: dict) -> str:
    parts = [str(intake.get(k) or "") for k in ("ideate", "assess", "title")]
    ideation = intake.get("ideation") if isinstance(intake.get("ideation"), dict) else {}
    parts += [str(ideation.get(k) or "") for k in ("problem_statement", "opportunity", "agent_rationale")]
    for c in intake.get("contracts") or []:
        if isinstance(c, dict):
            parts.append(str(c.get("name") or ""))
            parts.append(str(c.get("description") or ""))
    return " ".join(parts)


def _title(intake: dict) -> str:
    contracts = intake.get("contracts") or []
    if contracts and isinstance(contracts[0], dict) and contracts[0].get("name"):
        return str(contracts[0]["name"])
    first_line = str(intake.get("ideate") or intake.get("title") or "Untitled intake").strip()
    return first_line.split("\n")[0][:80] or "Untitled intake"


def fetch_corpus() -> list[dict]:
    try:
        return db.list_intakes(limit=CORPUS_LIMIT)
    except Exception:  # noqa: BLE001 - search degrades to no matches
        return []


def search(text: str, top_k: int = 5) -> list[dict]:
    corpus = fetch_corpus()
    if not corpus or not text.strip():
        return []
    docs = [_tokenize(_doc_text(i)) for i in corpus]
    df: Counter = Counter()
    for tokens in docs:
        df.update(set(tokens))
    n = len(docs)

    def vec(tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        return {t: (c / len(tokens)) * math.log((n + 1) / (df.get(t, 0) + 1)) for t, c in tf.items()} if tokens else {}

    def cosine(a: dict, b: dict) -> float:
        dot = sum(w * b.get(t, 0.0) for t, w in a.items())
        na = math.sqrt(sum(w * w for w in a.values()))
        nb = math.sqrt(sum(w * w for w in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    query = vec(_tokenize(text))
    scored = []
    for intake, tokens in zip(corpus, docs):
        score = cosine(query, vec(tokens))
        if score > 0.05:
            snippet = _doc_text(intake).strip().replace("\n", " ")[:160]
            scored.append({
                "id": str(intake.get("id") or ""),
                "title": _title(intake),
                "score": round(score, 4),
                "snippet": snippet,
            })
    scored.sort(key=lambda m: m["score"], reverse=True)
    return scored[:top_k]
