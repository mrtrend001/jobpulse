"""FastAPI application serving the JobPulse API and web UI."""

from __future__ import annotations

import json
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.analyzer import analyze_job
from app.config import EVALS_PATH, MAX_RESUME_CHARS, STATIC_DIR, openai_api_key
from app.db import get_session_factory, init_db, reset_engine
from app.matcher import match_resume
from app.repository import (
    all_jobs,
    apply_analysis,
    get_job,
    job_to_out,
    list_jobs,
    seed_if_empty,
    upsert_jobs,
)
from app.schemas import (
    AnalyzeResponse,
    EvalResults,
    JobListResponse,
    JobOut,
    MatchRequest,
    MatchResponse,
    SyncResponse,
)
from app.sync import fetch_live_internships

_rate_windows: dict[str, deque[float]] = defaultdict(deque)


def _client_key(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip() or "anon"
    if request.client and request.client.host:
        return request.client.host
    return "anon"


def enforce_rate_limit(request: Request, bucket: str, limit: int, window_s: float) -> None:
    key = f"{bucket}:{_client_key(request)}"
    now = time.time()
    events = _rate_windows[key]
    while events and now - events[0] > window_s:
        events.popleft()
    if len(events) >= limit:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait and try again.")
    events.append(now)


def get_db() -> Session:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    reset_engine()
    init_db()
    session = get_session_factory()()
    try:
        seed_if_empty(session)
    finally:
        session.close()
    yield


app = FastAPI(
    title="JobPulse",
    description="AI internship and job intelligence API for CS students.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "openai_configured": bool(openai_api_key()),
        "engine": "openai" if openai_api_key() else "local",
    }


@app.post("/api/sync", response_model=SyncResponse)
def sync_jobs(request: Request, db: Session = Depends(get_db)) -> SyncResponse:
    enforce_rate_limit(request, "sync", limit=4, window_s=60)
    rows, ok, failed = fetch_live_internships()
    inserted, skipped = upsert_jobs(db, rows)
    return SyncResponse(
        fetched=len(rows),
        inserted=inserted,
        skipped_duplicates=skipped,
        companies_ok=ok,
        companies_failed=failed,
        engine="local",
    )


@app.get("/api/jobs", response_model=JobListResponse)
def get_jobs(
    company: str | None = None,
    role_type: str | None = None,
    skill: str | None = None,
    search: str | None = None,
    sponsorship_only: bool = False,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> JobListResponse:
    total, jobs = list_jobs(
        db,
        company=company,
        role_type=role_type,
        skill=skill,
        search=search,
        sponsorship_only=sponsorship_only,
        limit=limit,
        offset=offset,
    )
    return JobListResponse(
        total=total,
        limit=limit,
        offset=offset,
        jobs=[job_to_out(job) for job in jobs],
    )


@app.get("/api/jobs/{job_id}", response_model=JobOut)
def get_job_detail(job_id: int, db: Session = Depends(get_db)) -> JobOut:
    job = get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_to_out(job)


@app.post("/api/jobs/{job_id}/analyze", response_model=AnalyzeResponse)
def analyze_job_endpoint(job_id: int, request: Request, db: Session = Depends(get_db)) -> AnalyzeResponse:
    enforce_rate_limit(request, "analyze", limit=20, window_s=60)
    job = get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    analysis, engine = analyze_job(job.title, job.company, job.description)
    apply_analysis(job, analysis, engine)
    db.commit()
    db.refresh(job)
    return AnalyzeResponse(job_id=job.id, engine=engine, analysis=analysis)  # type: ignore[arg-type]


@app.post("/api/match", response_model=MatchResponse)
def match_endpoint(payload: MatchRequest, request: Request, db: Session = Depends(get_db)) -> MatchResponse:
    enforce_rate_limit(request, "match", limit=12, window_s=60)
    resume = payload.resume_text.strip()
    if len(resume) < 20:
        raise HTTPException(status_code=400, detail="Resume text is too short")
    if len(resume) > MAX_RESUME_CHARS:
        raise HTTPException(status_code=400, detail="Resume text is too long")
    jobs = all_jobs(db)
    engine, resume_skills, ranked = match_resume(resume, jobs)
    return MatchResponse(
        engine=engine,  # type: ignore[arg-type]
        resume_skills=resume_skills,
        matches=[
            {
                "job": job_to_out(item["job"]),
                "score": item["score"],
                "matched_skills": item["matched_skills"],
                "missing_skills": item["missing_skills"],
                "explanation": item["explanation"],
            }
            for item in ranked[:25]
        ],
    )


@app.get("/api/evals", response_model=EvalResults)
def get_evals() -> EvalResults:
    path = Path(EVALS_PATH)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Evaluation results are not available yet")
    data = json.loads(path.read_text(encoding="utf-8"))
    return EvalResults.model_validate(data)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/og.jpg")
def open_graph_image() -> FileResponse:
    return FileResponse(STATIC_DIR / "og.jpg", media_type="image/jpeg")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
