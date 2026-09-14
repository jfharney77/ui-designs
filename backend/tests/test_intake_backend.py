"""Smoke tests for the core intake service: health, auth, CRUD, status
workflow with role gates, validation, and the print view."""

# Carried over from the superseded agent-intake/backend (JSON-file store): the
# wizard posts its whole payload, and every section must round-trip.
WIZARD_SECTIONS = {
    "intake_type": "customer-support",
    "ideation": {"problem_statement": "Manual ticket triage", "opportunity": "Faster routing",
                 "agent_rationale": "Judgment across systems"},
    "stakeholders": {"stakeholders": [{"name": "Ops", "role": "Lead", "stance": "align"}]},
    "signoff": {"approvals": [{"approver": "VP", "decision": "approve"}], "approved": True},
    "pathdecision": {"chosen_path": "build", "justification": "No vendor fit", "decided": True},
    "comments": {"Ideate": [{"text": "looks good"}]},
}

VALID_INTAKE = {
    "completedAt": "2026-07-24T12:00:00Z",
    "steps": ["ideate text", "assess text", "signoff", "spec", "path"],
    "contracts": [{"name": "Triage Agent", "description": "Routes tickets",
                   "latency_ms": 2000, "ucr": 0.9}],
    "title": "Ticket triage agent",
    **WIZARD_SECTIONS,  # satisfies every gate (see test_gates.py)
}


def _create(client):
    r = client.post("/api/intakes", json=VALID_INTAKE)
    assert r.status_code == 201, r.text
    return r.json()


def test_health(client):
    body = client.get("/api/health").json()
    assert body["ok"] is True
    assert body["dev_mode"] is True


def test_login_success_and_failure(client):
    r = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert r.status_code == 200
    body = r.json()
    assert body["role"] == "admin"
    assert body["access_token"]

    r = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert r.status_code == 401


def test_create_get_list_intake(client):
    record = _create(client)
    assert record["status"] == "submitted"
    assert record["title"] == "Ticket triage agent"
    assert record["contracts"][0]["name"] == "Triage Agent"

    detail = client.get(f"/api/intakes/{record['id']}").json()
    assert detail["id"] == record["id"]
    assert any(e["action"] == "created" for e in detail["audit"])

    listed = client.get("/api/intakes").json()
    assert any(i["id"] == record["id"] for i in listed)


def test_get_missing_intake_404(client):
    assert client.get("/api/intakes/nope").status_code == 404


def test_invalid_contract_rejected(client):
    bad = dict(VALID_INTAKE, contracts=[{"name": "X", "description": "y",
                                         "latency_ms": 100, "ucr": 2.0}])
    assert client.post("/api/intakes", json=bad).status_code == 422


def test_status_workflow_and_audit(client):
    record = _create(client)
    intake_id = record["id"]

    # Illegal transition: submitted -> approved
    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "approved", "comment": ""})
    assert r.status_code == 409

    # submitted -> in-review -> approved (dev identity is admin)
    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "in-review", "comment": "looking"})
    assert r.status_code == 200
    assert r.json()["status"] == "in-review"

    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "approved", "comment": "ship it"})
    assert r.json()["status"] == "approved"

    detail = client.get(f"/api/intakes/{intake_id}").json()
    actions = [e["action"] for e in detail["audit"]]
    assert "status:submitted->in-review" in actions
    assert "status:in-review->approved" in actions


def test_role_gates(client, token_for):
    record = _create(client)
    intake_id = record["id"]

    # Submitter cannot review.
    bob = token_for("bob", "bob123")
    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "in-review", "comment": ""},
                    headers={"Authorization": f"Bearer {bob}"})
    assert r.status_code == 403

    # Approver can review + reject, but cannot archive (admin only).
    alice = token_for("alice", "alice123")
    for status in ("in-review", "rejected"):
        r = client.post(f"/api/intakes/{intake_id}/status",
                        json={"status": status, "comment": ""},
                        headers={"Authorization": f"Bearer {alice}"})
        assert r.status_code == 200, r.text
    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "archived", "comment": ""},
                    headers={"Authorization": f"Bearer {alice}"})
    assert r.status_code == 403

    admin = token_for("admin", "admin123")
    r = client.post(f"/api/intakes/{intake_id}/status",
                    json={"status": "archived", "comment": ""},
                    headers={"Authorization": f"Bearer {admin}"})
    assert r.status_code == 200
    assert r.json()["status"] == "archived"


def test_print_view(client):
    record = _create(client)
    r = client.get(f"/api/intakes/{record['id']}/print")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert record["id"] in r.text
    assert "Triage Agent" in r.text


def test_wizard_sections_roundtrip(client):
    r = client.post("/api/intakes", json=VALID_INTAKE)
    assert r.status_code == 201, r.text
    record = r.json()
    for key, value in WIZARD_SECTIONS.items():
        assert record[key] == value
    assert client.get(f"/api/intakes/{record['id']}").json()["ideation"] == WIZARD_SECTIONS["ideation"]


def test_extra_keys_preserved(client):
    r = client.post("/api/intakes", json=dict(VALID_INTAKE, custom_field="kept"))
    assert r.status_code == 201
    assert r.json()["custom_field"] == "kept"


def test_zero_latency_contract_rejected(client):
    bad = dict(VALID_INTAKE, contracts=[{"name": "X", "description": "y",
                                         "latency_ms": 0, "ucr": 0.5}])
    assert client.post("/api/intakes", json=bad).status_code == 422


def test_ai_similar_reads_stored_intakes_in_process(client, ai, monkeypatch):
    unique = dict(VALID_INTAKE, title="Zebrafish genome annotation agent")
    unique["ideation"] = {"problem_statement": "zebrafish genome annotation backlog",
                          "opportunity": "", "agent_rationale": ""}
    record = client.post("/api/intakes", json=unique).json()
    monkeypatch.setenv("AI_PROVIDER", "stub")
    body = client.post("/api/ai/similar", json={"text": "zebrafish genome annotation"}).json()
    assert body["matches"][0]["id"] == record["id"]
