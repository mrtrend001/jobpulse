"""Fetch internship postings from public Greenhouse and Lever boards."""

from __future__ import annotations

import re
from typing import Any

import httpx

from app.config import (
    GREENHOUSE_BOARDS,
    HTTP_TIMEOUT_SECONDS,
    LEVER_BOARDS,
    MAX_DESCRIPTION_CHARS,
    MAX_DETAIL_FETCHES,
    MAX_NEW_JOBS_PER_SYNC,
)
from app.textutil import clip, safe_http_url, strip_html

INTERN_RE = re.compile(r"(?<![A-Za-z])(intern(?:ship)?s?|co-?ops?)(?![A-Za-z])", re.IGNORECASE)
TECH_RE = re.compile(
    r"software|developer|data scien|machine learning|\bml\b|\bai\b|research|"
    r"security|infrastructure|backend|frontend|full[- ]?stack|sre|devops|platform|"
    r"systems engineer|quant|applied scien|computer vision|\bnlp\b|forward deployed|"
    r"software engineer|engineering intern",
    re.IGNORECASE,
)
EXCLUDE_RE = re.compile(
    r"program manager|recruit|sourcer|marketing|sales intern|legal intern|finance intern|"
    r"accounting intern|people intern|hr intern|hardware|industrialization|mechanical|"
    r"high school|quality engineer|field quality",
    re.IGNORECASE,
)


def is_target_internship(title: str) -> bool:
    if not title or not INTERN_RE.search(title):
        return False
    if EXCLUDE_RE.search(title):
        return False
    return bool(TECH_RE.search(title))


def _client() -> httpx.Client:
    return httpx.Client(
        timeout=HTTP_TIMEOUT_SECONDS,
        headers={"User-Agent": "JobPulse/1.0 (portfolio demo; public job boards)"},
        follow_redirects=True,
    )


def fetch_greenhouse_internships(client: httpx.Client, board: str) -> list[dict[str, Any]]:
    list_url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
    response = client.get(list_url)
    response.raise_for_status()
    jobs = response.json().get("jobs") or []
    selected: list[dict[str, Any]] = []
    for job in jobs:
        title = job.get("title") or ""
        if not is_target_internship(title):
            continue
        job_id = job.get("id")
        if job_id is None:
            continue
        detail_url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}?content=true"
        detail = client.get(detail_url)
        detail.raise_for_status()
        payload = detail.json()
        location = None
        if isinstance(payload.get("location"), dict):
            location = payload["location"].get("name")
        description = clip(strip_html(payload.get("content") or ""), MAX_DESCRIPTION_CHARS)
        selected.append(
            {
                "external_id": f"greenhouse:{board}:{job_id}",
                "source": "greenhouse",
                "company": (payload.get("company_name") or board).strip(),
                "title": title.strip(),
                "location": location,
                "url": safe_http_url(payload.get("absolute_url") or job.get("absolute_url")),
                "description": description or title,
                "posted_at": payload.get("first_published") or payload.get("updated_at"),
            }
        )
        if len(selected) >= 6:
            break
    return selected


def fetch_lever_internships(client: httpx.Client, board: str) -> list[dict[str, Any]]:
    url = f"https://api.lever.co/v0/postings/{board}?mode=json"
    response = client.get(url)
    response.raise_for_status()
    postings = response.json()
    if not isinstance(postings, list):
        return []
    selected: list[dict[str, Any]] = []
    for posting in postings:
        title = posting.get("text") or ""
        if not is_target_internship(title):
            continue
        posting_id = posting.get("id")
        if not posting_id:
            continue
        categories = posting.get("categories") or {}
        location = categories.get("location") if isinstance(categories, dict) else None
        description = posting.get("descriptionPlain") or strip_html(posting.get("description") or "")
        selected.append(
            {
                "external_id": f"lever:{board}:{posting_id}",
                "source": "lever",
                "company": board.title(),
                "title": title.strip(),
                "location": location,
                "url": safe_http_url(posting.get("hostedUrl") or posting.get("applyUrl")),
                "description": clip(description or title, MAX_DESCRIPTION_CHARS),
                "posted_at": str(posting.get("createdAt") or "") or None,
            }
        )
        if len(selected) >= 8:
            break
    return selected


def fetch_live_internships() -> tuple[list[dict[str, Any]], list[str], list[str]]:
    collected: list[dict[str, Any]] = []
    ok: list[str] = []
    failed: list[str] = []
    detail_fetches = 0
    with _client() as client:
        for board in GREENHOUSE_BOARDS:
            if detail_fetches >= MAX_DETAIL_FETCHES or len(collected) >= MAX_NEW_JOBS_PER_SYNC:
                break
            try:
                batch = fetch_greenhouse_internships(client, board)
                collected.extend(batch)
                detail_fetches += len(batch)
                ok.append(board)
            except Exception:
                failed.append(board)
        for board in LEVER_BOARDS:
            if len(collected) >= MAX_NEW_JOBS_PER_SYNC:
                break
            try:
                batch = fetch_lever_internships(client, board)
                collected.extend(batch)
                ok.append(board)
            except Exception:
                failed.append(board)
    return collected[:MAX_NEW_JOBS_PER_SYNC], ok, failed
