"""Agent Intake backend — FastAPI service that persists submitted intakes.

Matches the frontend contract: the wizard POSTs its full payload to
POST /api/intakes on submit. Intakes are stored as newline-delimited records
in a JSON file next to this module.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DATA_FILE = Path(__file__).parent / "data" / "intakes.json"

app = FastAPI(title="Agent Intake API", version="1.0.0")

# The design prototypes fetch from a browser origin (Vite dev server); allow any
# local origin so the wizard can POST without a proxy.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Contract(BaseModel):
    name: str
    description: str
    latency_ms: float = Field(gt=0)
    ucr: float = Field(ge=0, le=1)


class IntakePayload(BaseModel):
    """The wizard's submission shape. Extra keys are kept, not rejected."""

    model_config = {"extra": "allow"}

    completedAt: str | None = None
    steps: list[str] = []
    intake_type: str | None = None
    ideation: dict[str, Any] | None = None
    stakeholders: dict[str, Any] | None = None
    signoff: dict[str, Any] | None = None
    contracts: list[Contract] = []
    pathdecision: dict[str, Any] | None = None
    comments: dict[str, Any] = {}


def _load() -> list[dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text() or "[]")
    except (json.JSONDecodeError, OSError):
        return []


def _save(records: list[dict[str, Any]]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(records, indent=2))


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/intakes")
def list_intakes() -> list[dict[str, Any]]:
    return _load()


@app.get("/api/intakes/{intake_id}")
def get_intake(intake_id: str) -> dict[str, Any]:
    for rec in _load():
        if rec.get("id") == intake_id:
            return rec
    raise HTTPException(status_code=404, detail="Intake not found")


@app.post("/api/intakes", status_code=201)
def create_intake(payload: IntakePayload) -> dict[str, Any]:
    records = _load()
    record = {
        "id": str(uuid.uuid4()),
        "receivedAt": datetime.now(timezone.utc).isoformat(),
        **payload.model_dump(),
    }
    records.append(record)
    _save(records)
    return record
