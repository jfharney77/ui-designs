"""Intake service: persistence, auth/roles, status workflow, notifications,
print export, scheduled reminders, and AI assistance (/api/ai/*) for the
Agent Intake wizard. This is the app's only backend.

Run: ./run.sh (uvicorn on port 8500). See README.md for the endpoint table."""
import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
    _here = Path(__file__).resolve().parent
    load_dotenv(_here / ".env")
    # Pre-merge location of the AI provider config; read if still present.
    load_dotenv(_here.parent / "ai-backend" / ".env")
except ImportError:  # python-dotenv is optional; env vars still work
    pass

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

import auth
import db
import gates
import notify
import reminders
from ai.routes import router as ai_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
log = logging.getLogger("intake.api")

NOTIFY_SWEEP_SECONDS = float(os.environ.get("NOTIFY_SWEEP_SECONDS", "30"))

# Status workflow (intake-status-workflow.md): graph + role gates, enforced here only.
TRANSITIONS = {
    "submitted": {"in-review", "rejected"},
    "in-review": {"approved", "rejected"},
    "approved": {"archived"},
    "rejected": {"archived"},
}
TRANSITION_ROLES = {
    "in-review": ("approver", "admin"),
    "approved": ("approver", "admin"),
    "rejected": ("approver", "admin"),
    "archived": ("admin",),
}


class Contract(BaseModel):
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    latency_ms: float = Field(gt=0)
    ucr: float = Field(ge=0, le=1)


class IntakeIn(BaseModel):
    """The wizard's `intake:submitted` payload. Extra keys are kept, not rejected."""

    model_config = {"extra": "allow"}

    completedAt: Optional[str] = None
    steps: list[str] = []
    contracts: list[Contract] = []
    title: Optional[str] = None
    intake_type: Optional[str] = None
    ideation: Optional[dict[str, Any]] = None
    stakeholders: Optional[dict[str, Any]] = None
    signoff: Optional[dict[str, Any]] = None
    pathdecision: Optional[dict[str, Any]] = None
    comments: dict[str, Any] = {}


class LoginIn(BaseModel):
    username: str
    password: str


class StatusIn(BaseModel):
    status: str
    comment: str = ""


class TargetIn(BaseModel):
    kind: str = Field(pattern="^(email|webhook)$")
    address: str = Field(min_length=1)
    secret: str = ""


async def _background_loops():
    last_reminder = 0.0
    while True:
        try:
            notify.deliver_due_jobs()
            loop_time = asyncio.get_event_loop().time()
            if loop_time - last_reminder >= reminders.SWEEP_SECONDS:
                reminders.sweep()
                last_reminder = loop_time
        except Exception:  # noqa: BLE001 - a failed sweep must not kill the loop
            log.exception("background sweep failed")
        await asyncio.sleep(NOTIFY_SWEEP_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    task = asyncio.create_task(_background_loops())
    yield
    task.cancel()


app = FastAPI(title="Agent Intake Service", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ai_router)


@app.get("/api/health")
def health():
    return {"ok": True, "dev_mode": auth.DEV_MODE}


@app.post("/api/auth/login")
def login(body: LoginIn):
    result = auth.login(body.username, body.password)
    if result is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return result


@app.get("/api/auth/me")
def me(identity: dict = Depends(auth.current_identity)):
    return identity


@app.get("/api/intakes")
def list_intakes(limit: int = 50, offset: int = 0, include_archived: bool = False):
    return db.list_intakes(limit=limit, offset=offset, include_archived=include_archived)


@app.get("/api/intakes/{intake_id}")
def get_intake(intake_id: str):
    record = db.get_intake(intake_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Intake not found")
    return record


@app.post("/api/intakes/check")
def check_intake(body: IntakeIn, step: int = Query(5, ge=1, le=5)):
    """Dry-run the gates up to `step`; persists nothing. The wizard advances only
    when this says ok, so client and server cannot disagree about a gate."""
    failures = gates.evaluate(body.model_dump(), through_step=step)
    return {"ok": not failures, "step": step, "failures": failures}


@app.post("/api/intakes", status_code=201)
def create_intake(body: IntakeIn, identity: dict = Depends(auth.current_identity)):
    payload = body.model_dump()
    failures = gates.evaluate(payload)
    if failures:
        raise HTTPException(status_code=422, detail={"error": "gate_check_failed", "failures": failures})
    record = db.create_intake(payload, submitted_by=identity["username"])
    notify.enqueue_for_intake(record["id"])
    return record


@app.post("/api/intakes/{intake_id}/status")
def change_status(intake_id: str, body: StatusIn, identity: dict = Depends(auth.current_identity)):
    record = db.get_intake(intake_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Intake not found")
    current = record["status"]
    if body.status not in TRANSITIONS.get(current, set()):
        raise HTTPException(status_code=409, detail=f"Illegal transition {current} -> {body.status}")
    auth.require_role(identity, TRANSITION_ROLES[body.status])
    db.set_status(intake_id, body.status)
    db.add_audit(intake_id, identity["username"], f"status:{current}->{body.status}", body.comment)
    return db.get_intake(intake_id)


@app.get("/api/intakes/{intake_id}/print", response_class=HTMLResponse)
def print_view(intake_id: str):
    record = db.get_intake(intake_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Intake not found")
    import printview
    return printview.render(record)


@app.get("/api/notification-targets")
def list_targets(identity: dict = Depends(auth.current_identity)):
    auth.require_role(identity, ("admin",))
    with db.connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT id, kind, address, active FROM notification_targets ORDER BY id")]


@app.post("/api/notification-targets", status_code=201)
def add_target(body: TargetIn, identity: dict = Depends(auth.current_identity)):
    auth.require_role(identity, ("admin",))
    with db.connect() as conn:
        cur = conn.execute(
            "INSERT INTO notification_targets (kind, address, secret) VALUES (?,?,?)",
            (body.kind, body.address, body.secret))
        return {"id": cur.lastrowid, "kind": body.kind, "address": body.address, "active": 1}


@app.delete("/api/notification-targets/{target_id}", status_code=204)
def remove_target(target_id: int, identity: dict = Depends(auth.current_identity)):
    auth.require_role(identity, ("admin",))
    with db.connect() as conn:
        conn.execute("UPDATE notification_targets SET active = 0 WHERE id = ?", (target_id,))


@app.post("/api/notifications/{job_id}/retry")
def retry_notification(job_id: int, identity: dict = Depends(auth.current_identity)):
    auth.require_role(identity, ("admin",))
    if not notify.retry_job(job_id):
        raise HTTPException(status_code=404, detail="Job not found")
    return {"ok": True}
