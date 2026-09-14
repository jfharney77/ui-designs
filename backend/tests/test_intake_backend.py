"""Smoke tests for the core intake service: health, auth, CRUD, status
workflow with role gates, validation, and the print view."""

VALID_INTAKE = {
    "completedAt": "2026-07-24T12:00:00Z",
    "steps": ["ideate text", "assess text", "signoff", "spec", "path"],
    "contracts": [{"name": "Triage Agent", "description": "Routes tickets",
                   "latency_ms": 2000, "ucr": 0.9}],
    "title": "Ticket triage agent",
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
