"""Edge cases: skill extraction, empty input, resume matching, and sync deduplication."""

from __future__ import annotations

from app.analyzer import analyze_local, detect_sponsorship
from app.schemas import JobAnalysis
from app.skills import extract_skills


def test_extract_skills_handles_empty_and_missing_text():
    assert extract_skills("") == []
    assert extract_skills("   ") == []
    assert extract_skills(None) == []


def test_extract_skills_normalizes_common_aliases():
    skills = extract_skills("Postgres, k8s, sklearn, reactjs, and golang.")
    assert set(skills) == {"Go", "React", "PostgreSQL", "Kubernetes", "scikit-learn"}
    assert len(skills) == len(set(skills))


def test_extract_skills_separates_c_family_and_ambiguous_letters():
    both = extract_skills("Experience with C and C++.")
    assert "C" in both
    assert "C++" in both

    csharp = extract_skills("C# and .NET services.")
    assert "C#" in csharp
    assert "C" not in csharp
    assert "C++" not in csharp

    assert "R" not in extract_skills("R")
    assert "R" in extract_skills("Statistical modeling in R.")
    assert "Spring" not in extract_skills("Our spring internship starts in May.")
    assert "Spring" in extract_skills("Java services built with Spring Boot.")


def test_extract_skills_does_not_repeat_a_skill_named_twice():
    skills = extract_skills("Python, python, and PYTHON scripting.")
    assert skills.count("Python") == 1


def test_local_analysis_of_empty_posting_is_still_valid():
    analysis = analyze_local("", "", "")
    JobAnalysis.model_validate(analysis.model_dump())
    assert analysis.skills == []
    assert analysis.role_type == "other"
    assert analysis.mentions_sponsorship is False
    assert analysis.summary


def test_sponsorship_denial_wins_over_a_positive_phrase():
    text = "We are unable to sponsor visas, though sponsorship is available for other teams."
    assert detect_sponsorship(text) is False
    assert detect_sponsorship("") is False


def test_match_rejects_empty_and_whitespace_resumes(client):
    assert client.post("/api/match", json={"resume_text": ""}).status_code == 422
    assert client.post("/api/match", json={"resume_text": "     "}).status_code == 422
    # Long enough to pass schema validation, but empty after trimming.
    blank = client.post("/api/match", json={"resume_text": " " * 30})
    assert blank.status_code == 400


def test_match_with_minimal_resume_without_known_skills(client):
    response = client.post(
        "/api/match",
        json={"resume_text": "Student interested in technology."},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["resume_skills"] == []
    assert payload["matches"]
    scores = [item["score"] for item in payload["matches"]]
    assert all(0 <= score <= 100 for score in scores)
    assert scores == sorted(scores, reverse=True)
    assert all(item["matched_skills"] == [] for item in payload["matches"])


def test_sync_deduplicates_repeats_inside_one_batch(client, monkeypatch):
    row = {
        "external_id": "greenhouse:demo:dup",
        "source": "greenhouse",
        "company": "DemoCo",
        "title": "Software Engineering Intern",
        "location": "Remote",
        "url": "https://example.com/jobs/dup",
        "description": "Backend internship using Python and PostgreSQL.",
        "posted_at": "2026-01-01",
    }
    monkeypatch.setattr(
        "app.main.fetch_live_internships",
        lambda: ([dict(row), dict(row)], ["demo"], []),
    )

    response = client.post("/api/sync")
    assert response.status_code == 200
    body = response.json()
    assert body["fetched"] == 2
    assert body["inserted"] == 1
    assert body["skipped_duplicates"] == 1

    listed = client.get("/api/jobs", params={"company": "DemoCo"})
    assert listed.json()["total"] == 1


def test_search_with_no_matches_returns_empty_list(client):
    response = client.get("/api/jobs", params={"search": "zzzzqqq"})
    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["jobs"] == []
