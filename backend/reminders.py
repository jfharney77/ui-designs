"""Reminder sweep: nudge on intakes stuck in a non-terminal status too long.
Time-in-status derives from the newest status/created audit event; reminder
de-duplication derives from the newest reminder event. See scheduled-reminders.md."""
import logging
import os
from datetime import datetime, timedelta, timezone

import db
import notify

log = logging.getLogger("intake.reminders")

THRESHOLD_HOURS = float(os.environ.get("REMINDER_THRESHOLD_HOURS", "48"))
SWEEP_SECONDS = float(os.environ.get("REMINDER_SWEEP_SECONDS", "300"))
NON_TERMINAL = ("submitted", "in-review")


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def sweep() -> int:
    """One pass; returns the number of reminders emitted."""
    threshold = timedelta(hours=THRESHOLD_HOURS)
    now = datetime.now(timezone.utc)
    sent = 0
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT id, status FROM intakes WHERE status IN (?,?)", NON_TERMINAL).fetchall()
    for row in rows:
        intake = db.get_intake(row["id"])
        status_events = [e for e in intake["audit"]
                         if e["action"] == "created" or e["action"].startswith("status:")]
        last_change = _parse(status_events[-1]["at"]) if status_events else now
        if now - last_change < threshold:
            continue
        reminder_events = [e for e in intake["audit"] if e["action"] == "reminder"]
        if reminder_events and now - _parse(reminder_events[-1]["at"]) < threshold:
            continue
        hours = int((now - last_change).total_seconds() // 3600)
        detail = f"in '{row['status']}' for {hours}h"
        db.add_audit(row["id"], "system", "reminder", detail)
        notify.enqueue_for_intake(row["id"], event="intake.reminder")
        log.info("REMINDER intake=%s %s", row["id"], detail)
        sent += 1
    return sent
