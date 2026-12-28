# JobPulse

**AI-powered internship intelligence for CS students.** JobPulse pulls real internship postings from public Greenhouse and Lever job boards, turns each posting into a strict structured analysis (skills, role type, visa sponsorship, experience level, summary), and ranks jobs against a resume with skill-gap analysis.

Built by **Batyrkhan Bolotbekov** · Python · FastAPI · Pydantic · SQLAlchemy / SQLite · OpenAI API · vanilla JavaScript

One FastAPI process serves the REST API, interactive OpenAPI docs at `/docs`, and the web UI.

## Why this project

Applying to internships means reading dozens of long postings and guessing which ones fit. JobPulse automates that with an LLM-style extraction pipeline that is **measured, not just demoed**: a labeled benchmark checks that the analysis is valid, accurate, and fast, and the app runs end to end **without any paid API key**.

## AI engineering highlights

- **Strict structured extraction.** Every analysis is validated against the Pydantic model `JobAnalysis` (`skills`, `role_type`, `mentions_sponsorship`, `experience_level`, `summary`). `role_type` is a closed `Literal` of `backend | fullstack | ai_ml | data | security | other`, so bad output cannot silently enter the database or API.
- **Pluggable LLM with a zero-key fallback.** With `OPENAI_API_KEY` set, `analyze_openai()` calls the Chat Completions API with `response_format: json_schema` and `strict: true`, then re-validates the result with Pydantic. Without a key, or if the API call fails, `analyze_local()` runs a deterministic engine: a canonical skill taxonomy with aliases and word-boundary regexes, a weighted role classifier, and sponsorship / experience detectors. Every response reports which engine produced it (`openai` or `local`).
- **Resume-to-job matching with skill gaps.** `match_resume()` blends skill overlap (68%) with text similarity (32%): OpenAI embeddings (`text-embedding-3-small`) when a key is present, otherwise a TF-IDF + cosine implementation written from scratch. Each match returns a 0–100 score, `matched_skills`, `missing_skills`, and a short explanation.
- **Real job-board ingestion.** `POST /api/sync` reads the public Greenhouse boards API (Stripe, Discord, Coinbase, Databricks, Figma, Cloudflare, Anthropic, Reddit, GitLab, and more) and the Palantir Lever board, keeps only technical intern / co-op titles, strips HTML, and deduplicates on a unique `external_id` (`greenhouse:<board>:<id>` / `lever:<board>:<id>`), so repeated syncs never create duplicates.
- **Evaluation benchmark.** `evals/run_eval.py` scores the analyzer on 25 hand-labeled internship postings and reports schema validity, skill precision / recall / F1, role accuracy, and p50 / p95 latency.
- **Tests and CI.** A `pytest` suite (22 tests) covers the API, filters, analysis, matching, validation errors, sync deduplication, storage fallback, and edge cases such as empty resume input and repeated IDs within one sync. GitHub Actions runs it on every push and pull request.

## Evaluation results

Latest benchmark of the local deterministic engine (no API key), from `evals/latest_results.json`:

| Metric | Result |
| --- | --- |
| Labeled postings | 25 |
| Schema validity | 100.0% |
| Skill precision | 0.9956 |
| Skill recall | 1.0000 |
| Skill F1 | 0.9976 |
| Role accuracy | 100.0% |
| Latency p50 | 0.356 ms |
| Latency p95 | 0.419 ms |

Latency depends on the machine, so re-running the benchmark can change the latency rows slightly; the accuracy metrics are deterministic.

## Architecture

```
Browser UI (static/)  ──►  FastAPI (app/main.py)
                             ├── POST /api/sync              app/sync.py        Greenhouse + Lever
                             ├── GET  /api/jobs              app/repository.py  SQLite via SQLAlchemy
                             ├── POST /api/jobs/{id}/analyze app/analyzer.py    OpenAI structured outputs | local
                             ├── POST /api/match             app/matcher.py     embeddings | TF-IDF + skill overlap
                             └── GET  /api/evals             evals/latest_results.json
```

```
jobpulse/
├── app/
│   ├── main.py         FastAPI routes, startup seeding, per-IP rate limits
│   ├── analyzer.py     OpenAI structured outputs + local deterministic analyzer
│   ├── matcher.py      Resume matching: embeddings / TF-IDF, skill-gap analysis
│   ├── skills.py       Canonical skill taxonomy and alias matching
│   ├── sync.py         Greenhouse / Lever ingestion and internship title filter
│   ├── repository.py   Queries, filters, seeding, external_id deduplication
│   ├── models.py       SQLAlchemy Job model
│   ├── schemas.py      Pydantic schemas, including JobAnalysis
│   ├── db.py           SQLite engine and sessions
│   ├── config.py       Settings, board lists, database path
│   ├── seed_data.py    24 starter internship postings
│   └── textutil.py     HTML stripping and text helpers
├── static/             Web UI: index.html, app.js, styles.css
├── evals/              Labeled dataset, benchmark runner, latest results
├── tests/              pytest suite
├── .github/workflows/  CI
└── requirements.txt
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Status and active engine (`openai` or `local`) |
| `POST` | `/api/sync` | Fetch live internships, deduplicate, persist |
| `GET` | `/api/jobs` | List jobs. Filters: `company`, `role_type`, `skill`, `search`, `sponsorship_only`, `limit`, `offset` |
| `GET` | `/api/jobs/{id}` | Job detail |
| `POST` | `/api/jobs/{id}/analyze` | Run structured analysis and store it |
| `POST` | `/api/match` | Rank jobs against resume text |
| `GET` | `/api/evals` | Latest benchmark results |
| `GET` | `/docs` | Interactive OpenAPI docs |

### Examples

With the server running on port 8000:

```bash
# Health check and active engine
curl http://127.0.0.1:8000/api/health

# Pull fresh internships from the public boards
curl -X POST http://127.0.0.1:8000/api/sync

# Search and filter jobs
curl "http://127.0.0.1:8000/api/jobs?search=backend&role_type=backend&skill=Python&limit=10"

# Job detail, then run structured analysis
curl http://127.0.0.1:8000/api/jobs/1
curl -X POST http://127.0.0.1:8000/api/jobs/1/analyze

# Rank jobs against a resume
curl -X POST http://127.0.0.1:8000/api/match \
  -H "Content-Type: application/json" \
  -d '{"resume_text": "CS student. Skills: Python, FastAPI, SQL, Docker, Git."}'

# Latest benchmark results
curl http://127.0.0.1:8000/api/evals
```

## Quick Start

Requires Python 3.11+.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). On first start an empty database is seeded with 24 internship postings, so the app is usable immediately.

**Optional OpenAI engine**

```bash
export OPENAI_API_KEY="your-key"          # Windows: $env:OPENAI_API_KEY="your-key"
# optional overrides: OPENAI_MODEL (default gpt-4o-mini),
#                     OPENAI_EMBEDDING_MODEL (default text-embedding-3-small)
```

**Tests and benchmark**

```bash
pytest -q
python evals/run_eval.py
```

## Web UI

- **Explore jobs:** search (press `/` to focus it), company / role / skill / sponsorship filters, a live sync button, skill tags, and a details drawer with on-demand analysis.
- **Resume matcher:** paste a resume or load a sample CS student resume, then review ranked 0–100 scores with matched and missing skills.
- **Evals & architecture:** the benchmark results and a short system overview.

## Design decisions

- **Reliable by default.** The app never depends on a paid key: if OpenAI is not configured or a request fails, the local engine takes over and the response says so.
- **Validate everything the model returns.** LLM output is constrained by a strict JSON schema and validated again by Pydantic before it is stored.
- **Idempotent sync.** A unique `external_id` plus an in-memory check of existing IDs means syncing twice is safe.
- **Safe ingestion.** Sync only reads a hardcoded list of public boards and never accepts a caller-supplied URL. Expensive endpoints (`sync`, `analyze`, `match`) have per-IP rate limits.
- **Privacy.** Resume text is used only for the match request and is not stored. Job descriptions are rendered as plain text in the UI.
