"""Local analyzer and skill extraction tests."""

from __future__ import annotations

from app.analyzer import analyze_local, detect_sponsorship
from app.schemas import JobAnalysis
from app.skills import extract_skills


def test_extract_skills_avoids_partial_language_matches():
    skills = extract_skills("Experience with C++, JavaScript, and Python.")
    assert "C++" in skills
    assert "C" not in skills
    assert "Java" not in skills
    assert "JavaScript" in skills
    assert "Python" in skills
    assert "Go" not in extract_skills("Grow as you go and spark innovation in the spring.")
    assert "Spark" not in extract_skills("We spark innovation every spring.")
    assert "Spring" not in extract_skills("Graduating in spring 2028.")
    assert "Go" in extract_skills("Proficiency in Python or Go.")
    assert "Spark" in extract_skills("Experience with Spark and Python.")


def test_local_analysis_schema_and_sponsorship():
    analysis = analyze_local(
        "Backend Engineering Intern",
        "Discord",
        "Python services with PostgreSQL. This internship does not provide visa sponsorship.",
    )
    JobAnalysis.model_validate(analysis.model_dump())
    assert analysis.role_type == "backend"
    assert analysis.mentions_sponsorship is False
    assert "Python" in analysis.skills
    assert detect_sponsorship("Visa sponsorship is available for this role.") is True
