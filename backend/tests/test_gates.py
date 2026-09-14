"""The wizard gates: the pure module (gates.evaluate) and its enforcement in
POST /api/intakes and POST /api/intakes/check."""

import copy

import gates
from test_intake_backend import VALID_INTAKE


def _record(**changes):
    record = copy.deepcopy(VALID_INTAKE)
    record.update(changes)
    return record


def _gate_names(failures):
    return [f["gate"] for f in failures]


# --- pure module -------------------------------------------------------------

def test_happy_path_passes_every_gate():
    assert gates.evaluate(_record()) == []


def test_blocker_present_fails_no_blockers():
    roster = {"stakeholders": [{"name": "Ops", "stance": "align"},
                               {"name": "Legal", "stance": "blocker"}]}
    failures = gates.evaluate(_record(stakeholders=roster))
    assert _gate_names(failures) == ["no_blockers"]
    assert failures[0]["step"] == 2
    assert "Legal" in failures[0]["message"]


def test_client_readiness_summary_is_not_trusted():
    roster = {"stakeholders": [{"name": "Legal", "stance": "blocker"}],
              "readiness": {"total": 1, "aligned": 1, "concerns": 0, "blockers": 0}}
    assert _gate_names(gates.evaluate(_record(stakeholders=roster))) == ["no_blockers"]


def test_zero_approvals_fails_exec_signoff():
    signoff = {"approvals": [{"approver": "VP", "decision": "needs-changes"}], "approved": True}
    failures = gates.evaluate(_record(signoff=signoff))
    assert _gate_names(failures) == ["exec_signoff"]
    assert "0 approvals" in failures[0]["message"]


def test_one_rejection_fails_exec_signoff_despite_approvals():
    signoff = {"approvals": [{"approver": "VP", "decision": "approve"},
                             {"approver": "CFO", "decision": "reject"}]}
    failures = gates.evaluate(_record(signoff=signoff))
    assert _gate_names(failures) == ["exec_signoff"]
    assert "1 rejection" in failures[0]["message"]


def test_no_contracts_fails_contracts_defined():
    assert _gate_names(gates.evaluate(_record(contracts=[]))) == ["contracts_defined"]


def test_missing_justification_fails_path_justified():
    pd = {"chosen_path": "build", "justification": "   ", "decided": True}
    failures = gates.evaluate(_record(pathdecision=pd))
    assert _gate_names(failures) == ["path_justified"]
    assert "justification" in failures[0]["message"]


def test_unknown_path_fails_path_justified():
    pd = {"chosen_path": "outsource", "justification": "cheap"}
    assert _gate_names(gates.evaluate(_record(pathdecision=pd))) == ["path_justified"]


def test_empty_record_fails_every_gate_in_wizard_order():
    assert _gate_names(gates.evaluate({})) == [
        "exec_signoff", "contracts_defined", "path_justified"]  # no roster means no blockers


def test_through_step_only_checks_earlier_gates():
    record = _record(contracts=[], pathdecision=None)
    assert gates.evaluate(record, through_step=3) == []
    assert _gate_names(gates.evaluate(record, through_step=4)) == ["contracts_defined"]


def test_malformed_sections_fail_closed():
    record = _record(stakeholders="nope", signoff=["approve"], pathdecision=42)
    assert _gate_names(gates.evaluate(record)) == ["exec_signoff", "path_justified"]


# --- enforcement -------------------------------------------------------------

def test_crafted_post_skipping_exec_signoff_is_rejected_by_name(client):
    crafted = _record(signoff=None)
    before = len(client.get("/api/intakes", params={"limit": 1000}).json())
    r = client.post("/api/intakes", json=crafted)
    assert r.status_code == 422
    detail = r.json()["detail"]
    assert detail["error"] == "gate_check_failed"
    assert _gate_names(detail["failures"]) == ["exec_signoff"]
    assert len(client.get("/api/intakes", params={"limit": 1000}).json()) == before


def test_submit_reports_every_failed_gate(client):
    r = client.post("/api/intakes", json={"contracts": []})
    assert r.status_code == 422
    assert _gate_names(r.json()["detail"]["failures"]) == [
        "exec_signoff", "contracts_defined", "path_justified"]


def test_check_endpoint_gates_step_advance(client):
    blocked = _record(stakeholders={"stakeholders": [{"name": "Legal", "stance": "blocker"}]})
    r = client.post("/api/intakes/check", params={"step": 2}, json=blocked)
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is False
    assert _gate_names(body["failures"]) == ["no_blockers"]

    early = {"stakeholders": {"stakeholders": [{"name": "Ops", "stance": "align"}]}}
    assert client.post("/api/intakes/check", params={"step": 2}, json=early).json()["ok"] is True
    assert client.post("/api/intakes/check", params={"step": 3}, json=early).json()["ok"] is False


def test_check_endpoint_persists_nothing(client):
    before = len(client.get("/api/intakes", params={"limit": 1000}).json())
    assert client.post("/api/intakes/check", json=_record()).json() == {"ok": True, "step": 5, "failures": []}
    assert len(client.get("/api/intakes", params={"limit": 1000}).json()) == before
