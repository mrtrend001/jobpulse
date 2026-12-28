"""Storage path tests for read-only hosts."""

from __future__ import annotations

import os
from pathlib import Path

from app import config


def test_database_path_falls_back_when_data_dir_is_read_only(tmp_path, monkeypatch):
    readonly = tmp_path / "data"
    readonly.mkdir()
    readonly.chmod(0o555)
    monkeypatch.delenv("JOBPULSE_DB", raising=False)
    monkeypatch.setattr(config, "DATA_DIR", readonly)
    monkeypatch.setattr(config, "DEFAULT_DB_PATH", readonly / "jobpulse.db")
    if os.name == "nt":
        # Windows ignores POSIX directory mode bits, so the write probe still succeeds.
        monkeypatch.setattr(config, "_directory_is_writable", lambda path: False)
    try:
        assert config.database_path() == Path("/tmp/jobpulse.db")
    finally:
        readonly.chmod(0o755)
