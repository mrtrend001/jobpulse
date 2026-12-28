"""Database operations for jobs."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.analyzer import analyze_local
from app.models import Job
from app.schemas import JobAnalysis, JobOut
from app.seed_data import SEED_JOBS


def job_to_out(job: Job) -> JobOut:
    return JobOut(
        id=job.id,
        external_id=job.external_id,
        source=job.source,
        company=job.company,
        title=job.title,
        location=job.location,
        url=job.url,
        description=job.description,
        role_type=job.role_type,  # type: ignore[arg-type]
        skills=list(job.skills or []),
        mentions_sponsorship=bool(job.mentions_sponsorship),
        experience_level=job.experience_level,
        summary=job.summary,
        analysis_engine=job.analysis_engine,  # type: ignore[arg-type]
        posted_at=job.posted_at,
    )


def apply_analysis(job: Job, analysis: JobAnalysis, engine: str) -> None:
    job.skills = analysis.skills
    job.role_type = analysis.role_type
    job.mentions_sponsorship = analysis.mentions_sponsorship
    job.experience_level = analysis.experience_level
    job.summary = analysis.summary
    job.analysis_engine = engine
    job.analyzed_at = datetime.now(timezone.utc)


def count_jobs(session: Session) -> int:
    return int(session.scalar(select(func.count()).select_from(Job)) or 0)


def seed_if_empty(session: Session) -> int:
    if count_jobs(session) > 0:
        return 0
    inserted = 0
    for row in SEED_JOBS:
        job = Job(
            external_id=row["external_id"],
            source=row["source"],
            company=row["company"],
            title=row["title"],
            location=row.get("location"),
            url=row.get("url"),
            description=row["description"],
        )
        analysis = analyze_local(job.title, job.company, job.description)
        apply_analysis(job, analysis, "local")
        session.add(job)
        inserted += 1
    session.commit()
    return inserted


def get_job(session: Session, job_id: int) -> Job | None:
    return session.get(Job, job_id)


def list_jobs(
    session: Session,
    *,
    company: str | None = None,
    role_type: str | None = None,
    skill: str | None = None,
    search: str | None = None,
    sponsorship_only: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> tuple[int, list[Job]]:
    stmt: Select[tuple[Job]] = select(Job)
    if company:
        stmt = stmt.where(func.lower(Job.company) == company.strip().lower())
    if role_type:
        stmt = stmt.where(Job.role_type == role_type.strip().lower())
    if sponsorship_only:
        stmt = stmt.where(Job.mentions_sponsorship.is_(True))
    if search:
        needle = f"%{search.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(Job.title).like(needle),
                func.lower(Job.company).like(needle),
                func.lower(Job.description).like(needle),
                func.lower(Job.location).like(needle),
            )
        )
    jobs = list(session.scalars(stmt.order_by(Job.company, Job.title)).all())
    if skill:
        wanted = skill.strip().lower()
        jobs = [job for job in jobs if any(wanted == str(item).lower() for item in (job.skills or []))]
    total = len(jobs)
    return total, jobs[offset : offset + limit]


def upsert_jobs(session: Session, rows: list[dict]) -> tuple[int, int]:
    inserted = 0
    skipped = 0
    existing = {
        external_id
        for external_id in session.scalars(select(Job.external_id)).all()
    }
    for row in rows:
        external_id = row["external_id"]
        if external_id in existing:
            skipped += 1
            continue
        job = Job(
            external_id=external_id,
            source=row["source"],
            company=row["company"],
            title=row["title"],
            location=row.get("location"),
            url=row.get("url"),
            description=row["description"],
            posted_at=row.get("posted_at"),
        )
        analysis = analyze_local(job.title, job.company, job.description)
        apply_analysis(job, analysis, "local")
        session.add(job)
        existing.add(external_id)
        inserted += 1
    session.commit()
    return inserted, skipped


def all_jobs(session: Session) -> list[Job]:
    return list(session.scalars(select(Job).order_by(Job.id)).all())
