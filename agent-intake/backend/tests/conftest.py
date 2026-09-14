"""Fixtures for the agent-intake wizard backend (port 8500, JSON-file store).

Imports this service's `main` after purging any same-named module from another
test package, and redirects DATA_FILE to a per-test temp file so tests never
touch backend/data/intakes.json."""

import sys
from pathlib import Path

import pytest

SERVICE_DIR = Path(__file__).resolve().parents[1]

sys.modules.pop("main", None)
sys.path.insert(0, str(SERVICE_DIR))

import main as wizard_main  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(wizard_main, "DATA_FILE", tmp_path / "intakes.json")
    return TestClient(wizard_main.app)
