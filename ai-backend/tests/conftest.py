"""Fixtures for the ai-backend (port 8600) service tests.

Each service in this repo has its own top-level `main` module, so before
importing we purge any previously imported service modules and put this
service's directory first on sys.path. Objects bound here keep working even
after another test package's conftest purges the names again."""

import sys
from pathlib import Path

import pytest

SERVICE_DIR = Path(__file__).resolve().parents[1]

for _name in ("main", "llm", "stubs", "similar", "schemas"):
    sys.modules.pop(_name, None)
sys.path.insert(0, str(SERVICE_DIR))

import main as ai_main  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture()
def ai():
    """The ai-backend main module (for monkeypatching llm/stubs/similar)."""
    return ai_main


@pytest.fixture()
def client(monkeypatch):
    """TestClient forced to stub mode so tests never touch the network."""
    monkeypatch.setenv("AI_PROVIDER", "stub")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    return TestClient(ai_main.app)
