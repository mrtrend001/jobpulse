"""Runtime configuration for JobPulse."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATIC_DIR = ROOT / "static"
EVALS_PATH = ROOT / "evals" / "latest_results.json"

DEFAULT_DB_PATH = DATA_DIR / "jobpulse.db"

# Public boards only. Sync never accepts a caller-supplied URL.
GREENHOUSE_BOARDS = (
    "stripe",
    "discord",
    "coinbase",
    "databricks",
    "figma",
    "cloudflare",
    "airbnb",
    "robinhood",
    "scaleai",
    "lyft",
    "duolingo",
    "asana",
    "datadog",
    "mongodb",
    "brex",
    "instacart",
    "dropbox",
    "vercel",
    "anthropic",
    "reddit",
    "gitlab",
)

LEVER_BOARDS = ("palantir",)

MAX_DETAIL_FETCHES = 48
MAX_NEW_JOBS_PER_SYNC = 40
HTTP_TIMEOUT_SECONDS = 18.0
MAX_RESUME_CHARS = 20_000
MAX_DESCRIPTION_CHARS = 24_000


def _directory_is_writable(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".jobpulse-write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def database_path() -> Path:
    override = os.environ.get("JOBPULSE_DB", "").strip()
    if override:
        return Path(override)
    # Published hosts mount the app read-only. SQLite still needs a writable file.
    if _directory_is_writable(DATA_DIR):
        return DEFAULT_DB_PATH
    return Path("/tmp/jobpulse.db")


def openai_api_key() -> str:
    return os.environ.get("OPENAI_API_KEY", "").strip()


def openai_model() -> str:
    return os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"


def openai_embedding_model() -> str:
    return (
        os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small").strip()
        or "text-embedding-3-small"
    )
