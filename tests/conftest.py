"""Shared pytest fixtures."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "jobpulse-test.db"
    monkeypatch.setenv("JOBPULSE_DB", str(db_path))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    from app import db
    from app.main import app

    db.reset_engine()
    with TestClient(app) as test_client:
        yield test_client
    db.reset_engine()
