"""Job analysis: OpenAI structured outputs when configured, local engine otherwise."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from app.config import openai_api_key, openai_model
from app.schemas import JobAnalysis, RoleType
from app.skills import extract_skills
from app.textutil import clip

ROLE_KEYWORDS: dict[RoleType, tuple[str, ...]] = {
    "ai_ml": (
        "machine learning",
        "deep learning",
        "research scientist",
        "applied scientist",
        "llm",
        "nlp",
        "computer vision",
        "pytorch",
        "tensorflow",
        "generative ai",
        "genai",
        "ml engineer",
        "ai research",
        "ai engineer",
    ),
    "data": (
        "data science",
        "data scientist",
        "data engineer",
        "analytics",
        "etl",
        "data warehouse",
        "business intelligence",
    ),
    "security": (
        "security engineer",
        "application security",
        "appsec",
        "infosec",
        "security intern",
        "cryptography",
        "penetration",
    ),
    "fullstack": (
        "full stack",
        "full-stack",
        "fullstack",
        "frontend and backend",
        "front-end and back-end",
    ),
    "backend": (
        "backend",
        "back-end",
        "back end",
        "api",
        "distributed systems",
        "platform engineer",
        "infrastructure",
        "systems engineer",
        "software engineer",
        "software engineering",
    ),
}

SPONSOR_YES = (
    "visa sponsorship",
    "will sponsor",
    "sponsorship available",
    "we sponsor",
    "h-1b sponsorship",
    "provide sponsorship",
    "sponsors visas",
    "immigration sponsorship",
)
SPONSOR_NO = (
    "no sponsorship",
    "not sponsor",
    "unable to sponsor",
    "without sponsorship",
    "does not sponsor",
    "do not sponsor",
    "sponsorship is not available",
    "will not sponsor",
    "cannot sponsor",
    "does not provide visa sponsorship",
    "does not provide sponsorship",
    "not provide visa sponsorship",
    "no visa sponsorship",
)


def classify_role(title: str, description: str) -> RoleType:
    title_l = (title or "").lower()
    blob = f"{title_l}\n{(description or '').lower()}"
    scores: dict[RoleType, int] = {key: 0 for key in ROLE_KEYWORDS}
    for role, keywords in ROLE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in title_l:
                scores[role] += 4
            elif keyword in blob:
                scores[role] += 1
    if "full-stack" in blob or "full stack" in blob or "fullstack" in blob:
        scores["fullstack"] += 5
    if ("react" in blob or "next.js" in blob) and ("node.js" in blob or "nodejs" in blob):
        scores["fullstack"] += 5

    # Prefer specialized tracks over the broad backend bucket when both fire.
    specialized = ("ai_ml", "data", "security", "fullstack")
    best_special = max(specialized, key=lambda role: scores[role])
    if scores[best_special] >= 4 or (
        scores[best_special] >= 2 and scores[best_special] >= scores["backend"]
    ):
        return best_special
    if scores["backend"] > 0:
        return "backend"
    if scores[best_special] > 0:
        return best_special
    return "other"


def detect_sponsorship(text: str) -> bool:
    blob = (text or "").lower()
    if any(phrase in blob for phrase in SPONSOR_NO):
        return False
    return any(phrase in blob for phrase in SPONSOR_YES)


def detect_experience(title: str, description: str) -> str:
    blob = f"{title}\n{description}".lower()
    if re.search(r"\bph\.?d\b", blob):
        return "PhD internship"
    if re.search(r"\b(intern|internship|co-?op)\b", blob):
        return "Internship"
    if "new grad" in blob or "university graduate" in blob:
        return "New grad"
    return "Internship"


def summarize(title: str, company: str, description: str, skills: list[str]) -> str:
    cleaned = re.sub(r"\s+", " ", description or "").strip()
    snippet = clip(cleaned, 220) if cleaned else "No description provided."
    skill_bit = ", ".join(skills[:5]) if skills else "general software skills"
    return f"{title} at {company}. Focus areas include {skill_bit}. {snippet}"


def analyze_local(title: str, company: str, description: str) -> JobAnalysis:
    text = f"{title}\n{description}"
    skills = extract_skills(text)
    analysis = JobAnalysis(
        skills=skills,
        role_type=classify_role(title, description),
        mentions_sponsorship=detect_sponsorship(text),
        experience_level=detect_experience(title, description),
        summary=summarize(title, company, description, skills),
    )
    return analysis


def _openai_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {openai_api_key()}",
        "Content-Type": "application/json",
    }


def analyze_openai(title: str, company: str, description: str) -> JobAnalysis:
    schema = JobAnalysis.model_json_schema()
    payload = {
        "model": openai_model(),
        "temperature": 0,
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "job_analysis",
                "strict": True,
                "schema": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "skills": {"type": "array", "items": {"type": "string"}},
                        "role_type": {
                            "type": "string",
                            "enum": ["backend", "fullstack", "ai_ml", "data", "security", "other"],
                        },
                        "mentions_sponsorship": {"type": "boolean"},
                        "experience_level": {"type": "string"},
                        "summary": {"type": "string"},
                    },
                    "required": [
                        "skills",
                        "role_type",
                        "mentions_sponsorship",
                        "experience_level",
                        "summary",
                    ],
                },
            },
        },
        "messages": [
            {
                "role": "system",
                "content": (
                    "Extract a structured analysis of an internship posting. "
                    "Use concise canonical skill names. "
                    "mentions_sponsorship is true only when the posting indicates visa sponsorship is available."
                ),
            },
            {
                "role": "user",
                "content": f"Company: {company}\nTitle: {title}\n\n{description[:12000]}",
            },
        ],
    }
    # schema is generated for documentation; the strict payload above is what the API receives.
    _ = schema
    with httpx.Client(timeout=30.0) as client:
        response = client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=_openai_headers(),
            json=payload,
        )
        response.raise_for_status()
        body: dict[str, Any] = response.json()
    content = body["choices"][0]["message"]["content"]
    data = json.loads(content)
    return JobAnalysis.model_validate(data)


def analyze_job(title: str, company: str, description: str) -> tuple[JobAnalysis, str]:
    if openai_api_key():
        try:
            return analyze_openai(title, company, description), "openai"
        except Exception:
            return analyze_local(title, company, description), "local"
    return analyze_local(title, company, description), "local"
