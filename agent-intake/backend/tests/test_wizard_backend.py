"""Smoke tests for the wizard submission backend (JSON-file persistence)."""

PAYLOAD = {
    "completedAt": "2026-07-24T12:00:00Z",
    "steps": ["done", "done", "done", "done", "done"],
    "intake_type": "automation",
    "ideation": {"problem": "Manual ticket triage"},
    "contracts": [{"name": "Triage Agent", "description": "Routes tickets",
                   "latency_ms": 2000, "ucr": 0.9}],
    "pathdecision": {"path": "build", "justification": "No vendor fit"},
}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_submit_and_fetch_roundtrip(client):
    r = client.post("/api/intakes", json=PAYLOAD)
    assert r.status_code == 201, r.text
    record = r.json()
    assert record["id"]
    assert record["receivedAt"]
    assert record["contracts"][0]["name"] == "Triage Agent"

    fetched = client.get(f"/api/intakes/{record['id']}").json()
    assert fetched == record

    listed = client.get("/api/intakes").json()
    assert [i["id"] for i in listed] == [record["id"]]


def test_extra_keys_preserved(client):
    r = client.post("/api/intakes", json=dict(PAYLOAD, custom_field="kept"))
    assert r.status_code == 201
    assert r.json()["custom_field"] == "kept"


def test_invalid_contract_rejected(client):
    bad = dict(PAYLOAD, contracts=[{"name": "X", "description": "y",
                                    "latency_ms": 0, "ucr": 0.5}])
    assert client.post("/api/intakes", json=bad).status_code == 422


def test_missing_intake_404(client):
    assert client.get("/api/intakes/nope").status_code == 404


def test_empty_store_lists_nothing(client):
    assert client.get("/api/intakes").json() == []
