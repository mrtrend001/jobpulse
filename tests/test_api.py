"""API, filtering, analysis, matching, and error-handling tests."""

from __future__ import annotations

from app.schemas import JobAnalysis


SAMPLE_RESUME = """
Alex Chen, Computer Science student.
Skills: Python, FastAPI, SQL, PostgreSQL, JavaScript, React, Git, Docker, Linux, REST, Pandas.
Built a FastAPI service with PostgreSQL and Docker. Coursework in algorithms and distributed systems.
"""


def test_health_and_seeded_jobs(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["engine"] == "local"

    response = client.get("/api/jobs")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] >= 20
    assert payload["jobs"]
    first = payload["jobs"][0]
    assert first["title"]
    assert isinstance(first["skills"], list)


def test_job_filters(client):
    stripe = client.get("/api/jobs", params={"company": "Stripe"})
    assert stripe.status_code == 200
    assert stripe.json()["total"] >= 1
    assert all(job["company"] == "Stripe" for job in stripe.json()["jobs"])

    backend = client.get("/api/jobs", params={"role_type": "backend"})
    assert backend.status_code == 200
    assert backend.json()["total"] >= 1
    assert all(job["role_type"] == "backend" for job in backend.json()["jobs"])

    python_jobs = client.get("/api/jobs", params={"skill": "Python"})
    assert python_jobs.status_code == 200
    assert python_jobs.json()["total"] >= 1
    assert all("Python" in job["skills"] for job in python_jobs.json()["jobs"])

    sponsored = client.get("/api/jobs", params={"sponsorship_only": True})
    assert sponsored.status_code == 200
    assert sponsored.json()["total"] >= 1
    assert all(job["mentions_sponsorship"] is True for job in sponsored.json()["jobs"])

    search = client.get("/api/jobs", params={"search": "PyTorch"})
    assert search.status_code == 200
    assert search.json()["total"] >= 1


def test_job_detail_analyze_and_404(client):
    listing = client.get("/api/jobs", params={"limit": 1})
    job_id = listing.json()["jobs"][0]["id"]

    detail = client.get(f"/api/jobs/{job_id}")
    assert detail.status_code == 200
    assert detail.json()["id"] == job_id

    analyzed = client.post(f"/api/jobs/{job_id}/analyze")
    assert analyzed.status_code == 200
    body = analyzed.json()
    assert body["engine"] == "local"
    JobAnalysis.model_validate(body["analysis"])
    assert body["analysis"]["summary"]

    missing = client.get("/api/jobs/999999")
    assert missing.status_code == 404

    missing_analyze = client.post("/api/jobs/999999/analyze")
    assert missing_analyze.status_code == 404


def test_resume_matching(client):
    response = client.post("/api/match", json={"resume_text": SAMPLE_RESUME})
    assert response.status_code == 200
    payload = response.json()
    assert payload["engine"] == "local"
    assert payload["matches"]
    scores = [item["score"] for item in payload["matches"]]
    assert scores == sorted(scores, reverse=True)
    top = payload["matches"][0]
    assert 0 <= top["score"] <= 100
    assert "matched_skills" in top
    assert "missing_skills" in top
    assert top["explanation"]


def test_match_validation_errors(client):
    too_short = client.post("/api/match", json={"resume_text": "short"})
    assert too_short.status_code == 422

    missing = client.post("/api/match", json={})
    assert missing.status_code == 422


def test_evals_endpoint(client):
    response = client.get("/api/evals")
    assert response.status_code in {200, 404}
    if response.status_code == 200:
        payload = response.json()
        assert payload["dataset_size"] >= 20
        assert "skill_f1" in payload


def test_ui_is_served(client):
    home = client.get("/")
    assert home.status_code == 200
    assert "JobPulse" in home.text
    docs = client.get("/docs")
    assert docs.status_code == 200
