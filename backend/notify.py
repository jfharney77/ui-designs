"""Notifications: log-based email stub + HMAC-signed webhooks, with a retry queue.
Jobs are enqueued when an intake is created (and by the reminder sweep); a
background loop delivers pending jobs whose next_attempt_at has passed."""
import hashlib
import hmac
import json
import logging
import urllib.request
from datetime import datetime, timedelta, timezone

import db

log = logging.getLogger("intake.notify")

# Exponential backoff schedule per attempt (seconds); exhausted -> dead.
BACKOFF = [60, 300, 1800, 7200]


def _now():
    return datetime.now(timezone.utc)


def enqueue_for_intake(intake_id: str, event: str = "intake.submitted"):
    with db.connect() as conn:
        targets = conn.execute("SELECT id FROM notification_targets WHERE active = 1").fetchall()
        for t in targets:
            conn.execute(
                "INSERT INTO notification_jobs (intake_id, target_id, event, next_attempt_at, created_at)"
                " VALUES (?,?,?,?,?)",
                (intake_id, t["id"], event, _now().isoformat(timespec="seconds"),
                 _now().isoformat(timespec="seconds")),
            )


def _send_email_stub(address: str, intake: dict, event: str):
    contracts = intake["contracts"]
    first = contracts[0]["name"] if contracts else intake["title"]
    more = f" (+{len(contracts) - 1} more)" if len(contracts) > 1 else ""
    log.info("EMAIL to=%s subject=%r event=%s intake=%s",
             address, f"New agent intake: {first}{more}", event, intake["id"])


def _send_webhook(address: str, secret: str, intake: dict, event: str, job_id: int):
    body = json.dumps({"event": event, "sent_at": _now().isoformat(timespec="seconds"),
                       "job_id": job_id, "intake": intake}).encode()
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    req = urllib.request.Request(address, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "X-Intake-Signature": signature,
    })
    with urllib.request.urlopen(req, timeout=10) as resp:
        if resp.status >= 300:
            raise RuntimeError(f"webhook returned {resp.status}")


def deliver_due_jobs():
    """One sweep: try every pending job that is due. Returns number attempted."""
    now_s = _now().isoformat(timespec="seconds")
    with db.connect() as conn:
        jobs = conn.execute(
            "SELECT j.*, t.kind, t.address, t.secret FROM notification_jobs j"
            " JOIN notification_targets t ON t.id = j.target_id"
            " WHERE j.state = 'pending' AND j.next_attempt_at <= ?", (now_s,)).fetchall()
    attempted = 0
    for job in jobs:
        attempted += 1
        intake = db.get_intake(job["intake_id"])
        try:
            if job["kind"] == "email":
                _send_email_stub(job["address"], intake, job["event"])
            else:
                _send_webhook(job["address"], job["secret"], intake, job["event"], job["id"])
            with db.connect() as conn:
                conn.execute("UPDATE notification_jobs SET state='sent', attempts=attempts+1 WHERE id=?",
                             (job["id"],))
        except Exception as exc:  # noqa: BLE001 - any delivery failure schedules a retry
            attempts = job["attempts"] + 1
            if attempts > len(BACKOFF):
                state, next_at = "dead", job["next_attempt_at"]
            else:
                state = "pending"
                next_at = (_now() + timedelta(seconds=BACKOFF[attempts - 1])).isoformat(timespec="seconds")
            with db.connect() as conn:
                conn.execute(
                    "UPDATE notification_jobs SET state=?, attempts=?, last_error=?, next_attempt_at=? WHERE id=?",
                    (state, attempts, str(exc)[:500], next_at, job["id"]))
            log.warning("notification job %s failed (attempt %s): %s", job["id"], attempts, exc)
    return attempted


def retry_job(job_id: int) -> bool:
    with db.connect() as conn:
        row = conn.execute("SELECT id FROM notification_jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            return False
        conn.execute(
            "UPDATE notification_jobs SET state='pending', next_attempt_at=? WHERE id=?",
            (_now().isoformat(timespec="seconds"), job_id))
    return True
