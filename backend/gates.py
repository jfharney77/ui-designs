"""The wizard's gates, evaluated server-side. Pure: no FastAPI, no I/O.

The product is the gating, so the rules live here and nowhere else. The React
wizard asks the server (POST /api/intakes/check) before it advances a step, and
POST /api/intakes rejects any record that fails a gate, whatever the client
believed.

    gate               step  passes when
    no_blockers           2  no stakeholder on the roster has a "blocker" stance
    exec_signoff          3  at least one "approve" decision and no "reject"
    contracts_defined     4  at least one agent contract
    path_justified        5  a known delivery path and a non-empty justification

Counts come from the roster and the recorded decisions, never from the client's
own summaries (`readiness`, `approved`, `decided`), which a crafted POST could
simply assert.
"""

PATHS = ("build", "buy", "extend", "pilot")

# (gate name, step it guards), in wizard order.
GATES = [
    ("no_blockers", 2),
    ("exec_signoff", 3),
    ("contracts_defined", 4),
    ("path_justified", 5),
]


def _section(record: dict, key: str) -> dict:
    value = record.get(key)
    return value if isinstance(value, dict) else {}


def _items(value) -> list:
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def _no_blockers(record: dict):
    roster = _items(_section(record, "stakeholders").get("stakeholders"))
    blockers = [s for s in roster if s.get("stance") == "blocker"]
    if blockers:
        names = ", ".join(str(s.get("name") or "unnamed") for s in blockers)
        return f"Resolve blocker stances before continuing ({_plural(len(blockers), 'blocker')}: {names})."
    return None


def _exec_signoff(record: dict):
    decisions = [a.get("decision") for a in _items(_section(record, "signoff").get("approvals"))]
    approvals = decisions.count("approve")
    rejections = decisions.count("reject")
    if approvals == 0 or rejections > 0:
        return ("Exec sign-off requires at least one approval and no rejections "
                f"(recorded: {_plural(approvals, 'approval')}, {_plural(rejections, 'rejection')}).")
    return None


def _contracts_defined(record: dict):
    if not _items(record.get("contracts")):
        return "Define at least one agent contract before continuing."
    return None


def _path_justified(record: dict):
    pd = _section(record, "pathdecision")
    if pd.get("chosen_path") not in PATHS:
        return "Choose a delivery path (build, buy, extend, or pilot) before submitting."
    justification = pd.get("justification")
    if not isinstance(justification, str) or not justification.strip():
        return "Write a justification for the chosen path before submitting."
    return None


CHECKS = {
    "no_blockers": _no_blockers,
    "exec_signoff": _exec_signoff,
    "contracts_defined": _contracts_defined,
    "path_justified": _path_justified,
}


def evaluate(record: dict, through_step: int = 5) -> list:
    """Every failing gate that guards a step up to and including `through_step`,
    in wizard order, as {gate, step, message}. Empty means the record may move
    past `through_step` (or, at 5, be submitted)."""
    failures = []
    for gate, step in GATES:
        if step > through_step:
            break
        message = CHECKS[gate](record)
        if message:
            failures.append({"gate": gate, "step": step, "message": message})
    return failures
