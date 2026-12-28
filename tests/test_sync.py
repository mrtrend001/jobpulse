"""Sync filtering and deduplication tests."""

from __future__ import annotations

from app.sync import is_target_internship


def test_internship_title_filter():
    assert is_target_internship("Software Engineering Intern")
    assert is_target_internship("Machine Learning Intern, Summer 2027")
    assert is_target_internship("Forward Deployed Software Engineer, Internship")
    assert not is_target_internship("Internal Audit Manager")
    assert not is_target_internship("Software Engineer")
    assert not is_target_internship("Finance Intern")
    assert not is_target_internship("Intern Program Manager")
    assert not is_target_internship("Hardware Field Quality Engineer Intern")
    assert not is_target_internship("High School Internship, Software Engineering")


def test_sync_deduplicates_by_external_id(client, monkeypatch):
    fake_rows = [
        {
            "external_id": "greenhouse:demo:1",
            "source": "greenhouse",
            "company": "DemoCo",
            "title": "Software Engineering Intern",
            "location": "Remote",
            "url": "https://example.com/jobs/1",
            "description": "Backend internship using Python, PostgreSQL, and Docker. Visa sponsorship is available.",
            "posted_at": "2026-01-01",
        }
    ]

    monkeypatch.setattr(
        "app.main.fetch_live_internships",
        lambda: (fake_rows, ["demo"], []),
    )

    first = client.post("/api/sync")
    assert first.status_code == 200
    assert first.json()["inserted"] == 1
    assert first.json()["skipped_duplicates"] == 0

    second = client.post("/api/sync")
    assert second.status_code == 200
    assert second.json()["inserted"] == 0
    assert second.json()["skipped_duplicates"] == 1

    listed = client.get("/api/jobs", params={"company": "DemoCo"})
    assert listed.json()["total"] == 1
