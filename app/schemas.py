"""Pydantic request and response schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

RoleType = Literal["backend", "fullstack", "ai_ml", "data", "security", "other"]
EngineName = Literal["openai", "local"]


class JobAnalysis(BaseModel):
    skills: list[str]
    role_type: RoleType
    mentions_sponsorship: bool
    experience_level: str
    summary: str


class JobOut(BaseModel):
    id: int
    external_id: str
    source: str
    company: str
    title: str
    location: str | None = None
    url: str | None = None
    description: str
    role_type: RoleType | None = None
    skills: list[str] = Field(default_factory=list)
    mentions_sponsorship: bool = False
    experience_level: str | None = None
    summary: str | None = None
    analysis_engine: EngineName | None = None
    posted_at: str | None = None


class JobListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    jobs: list[JobOut]


class AnalyzeResponse(BaseModel):
    job_id: int
    engine: EngineName
    analysis: JobAnalysis


class MatchRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, max_length=20_000)


class MatchItem(BaseModel):
    job: JobOut
    score: int = Field(..., ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    explanation: str


class MatchResponse(BaseModel):
    engine: EngineName
    resume_skills: list[str]
    matches: list[MatchItem]


class SyncResponse(BaseModel):
    fetched: int
    inserted: int
    skipped_duplicates: int
    companies_ok: list[str]
    companies_failed: list[str]
    engine: EngineName


class EvalResults(BaseModel):
    dataset_size: int
    schema_validity_pct: float
    skill_precision: float
    skill_recall: float
    skill_f1: float
    role_accuracy: float
    latency_p50_ms: float
    latency_p95_ms: float
    engine: str
    generated_at: str
    notes: str | None = None
