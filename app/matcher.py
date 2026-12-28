"""Resume-to-job matching with OpenAI embeddings or local TF-IDF."""

from __future__ import annotations

import math
import re
from collections import Counter

import httpx

from app.analyzer import analyze_local
from app.config import openai_api_key, openai_embedding_model
from app.models import Job
from app.skills import extract_skills

TOKEN_RE = re.compile(r"[a-z0-9+#.]{2,}")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall((text or "").lower())


def _tfidf_vectors(documents: list[str]) -> list[dict[str, float]]:
    tokenized = [tokenize(doc) for doc in documents]
    df: Counter[str] = Counter()
    for tokens in tokenized:
        df.update(set(tokens))
    n_docs = max(len(documents), 1)
    vectors: list[dict[str, float]] = []
    for tokens in tokenized:
        tf = Counter(tokens)
        length = max(len(tokens), 1)
        vec: dict[str, float] = {}
        for term, count in tf.items():
            idf = math.log((1 + n_docs) / (1 + df[term])) + 1.0
            vec[term] = (count / length) * idf
        vectors.append(vec)
    return vectors


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(value * b.get(term, 0.0) for term, value in a.items())
    na = math.sqrt(sum(value * value for value in a.values()))
    nb = math.sqrt(sum(value * value for value in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


def _embed_openai(texts: list[str]) -> list[list[float]]:
    payload = {"model": openai_embedding_model(), "input": texts}
    headers = {
        "Authorization": f"Bearer {openai_api_key()}",
        "Content-Type": "application/json",
    }
    with httpx.Client(timeout=40.0) as client:
        response = client.post(
            "https://api.openai.com/v1/embeddings",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()["data"]
    data = sorted(data, key=lambda row: row["index"])
    return [row["embedding"] for row in data]


def _cosine_dense(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


def _job_skills(job: Job) -> list[str]:
    if job.skills:
        return list(job.skills)
    return analyze_local(job.title, job.company, job.description).skills


def _explanation(score: int, matched: list[str], missing: list[str], engine: str) -> str:
    if matched and missing:
        return (
            f"Score {score}/100 from the {engine} matcher. "
            f"Shared skills: {', '.join(matched[:6])}. "
            f"Gaps to close: {', '.join(missing[:5])}."
        )
    if matched:
        return (
            f"Score {score}/100 from the {engine} matcher. "
            f"The resume covers the extracted skills: {', '.join(matched[:8])}."
        )
    if missing:
        return (
            f"Score {score}/100 from the {engine} matcher. "
            f"Little skill overlap yet. The posting emphasizes {', '.join(missing[:6])}."
        )
    return f"Score {score}/100 from the {engine} matcher based on overall text similarity."


def match_resume(resume_text: str, jobs: list[Job]) -> tuple[str, list[str], list[dict]]:
    resume_skills = extract_skills(resume_text)
    resume_set = {skill.lower() for skill in resume_skills}
    engine = "local"
    similarities: list[float]

    docs = [f"{job.title}\n{job.company}\n{job.description}" for job in jobs]
    if openai_api_key() and jobs:
        try:
            vectors = _embed_openai([resume_text[:8000], *[doc[:8000] for doc in docs]])
            resume_vec = vectors[0]
            similarities = [_cosine_dense(resume_vec, vec) for vec in vectors[1:]]
            engine = "openai"
        except Exception:
            local_vecs = _tfidf_vectors([resume_text, *docs])
            similarities = [cosine(local_vecs[0], vec) for vec in local_vecs[1:]]
            engine = "local"
    else:
        local_vecs = _tfidf_vectors([resume_text, *docs]) if jobs else [{"_": 1.0}]
        similarities = [cosine(local_vecs[0], vec) for vec in local_vecs[1:]] if jobs else []

    ranked: list[dict] = []
    for job, similarity in zip(jobs, similarities):
        job_skills = _job_skills(job)
        matched = [skill for skill in job_skills if skill.lower() in resume_set]
        missing = [skill for skill in job_skills if skill.lower() not in resume_set]
        skill_score = (len(matched) / len(job_skills)) if job_skills else 0.0
        if job_skills and len(job_skills) < 3:
            skill_score *= len(job_skills) / 3
        # TF-IDF cosine on short postings is conservative, so stretch it before blending.
        stretched = min(1.0, similarity * 1.85)
        raw = 0.68 * skill_score + 0.32 * stretched
        score = int(round(max(0.0, min(1.0, raw)) * 100))
        ranked.append(
            {
                "job": job,
                "score": score,
                "matched_skills": matched,
                "missing_skills": missing,
                "explanation": _explanation(score, matched, missing, engine),
            }
        )
    ranked.sort(key=lambda item: (-item["score"], item["job"].company, item["job"].title))
    return engine, resume_skills, ranked
