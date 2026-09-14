"""Fixtures for the intake service (port 8500, SQLite + /api/ai/*) tests.

Points INTAKE_DB at a throwaway database and imports this service's modules
after purging any same-named modules another test package imported first."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

SERVICE_DIR = Path(__file__).resolve().parents[1]

_fd, _db_path = tempfile.mkstemp(prefix="intake-test-", suffix=".db")
os.close(_fd)
os.environ["INTAKE_DB"] = _db_path
os.environ["DEV_MODE"] = "1"

for _name in ("main", "auth", "db", "notify", "reminders", "printview",
              "ai", "ai.routes", "ai.llm", "ai.similar", "ai.stubs", "ai.schemas"):
    sys.modules.pop(_name, None)
sys.path.insert(0, str(SERVICE_DIR))

import ai.routes as ai_routes  # noqa: E402
import db as intake_db  # noqa: E402
import main as intake_main  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

intake_db.init_db()


@pytest.fixture(scope="session", autouse=True)
def _cleanup_db():
    yield
    try:
        os.unlink(_db_path)
    except OSError:
        pass


@pytest.fixture()
def client():
    # Plain TestClient (no context manager): requests work, but the lifespan
    # background notification loop is not started — tests stay synchronous.
    return TestClient(intake_main.app)


@pytest.fixture()
def ai():
    """The AI routes module (for monkeypatching llm/stubs/similar)."""
    return ai_routes


@pytest.fixture()
def ai_client(monkeypatch):
    """TestClient forced to stub AI mode so tests never touch the network."""
    monkeypatch.setenv("AI_PROVIDER", "stub")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    return TestClient(intake_main.app)


@pytest.fixture()
def token_for(client):
    def _login(username: str, password: str) -> str:
        r = client.post("/api/auth/login", json={"username": username, "password": password})
        assert r.status_code == 200, r.text
        return r.json()["access_token"]
    return _login
