"""Run the JobPulse analysis benchmark and write evals/latest_results.json."""

from __future__ import annotations

import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.analyzer import analyze_local
from app.schemas import JobAnalysis

DATASET_PATH = Path(__file__).resolve().parent / "dataset.json"
RESULTS_PATH = Path(__file__).resolve().parent / "latest_results.json"


def _norm(skills: list[str]) -> set[str]:
    return {skill.strip().lower() for skill in skills if skill and skill.strip()}


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * pct
    low = int(rank)
    high = min(low + 1, len(ordered) - 1)
    weight = rank - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def main() -> int:
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    if len(dataset) < 20:
        raise SystemExit("evals/dataset.json must contain at least 20 labeled postings")

    valid = 0
    role_hits = 0
    precision_scores: list[float] = []
    recall_scores: list[float] = []
    f1_scores: list[float] = []
    latencies: list[float] = []

    for row in dataset:
        started = time.perf_counter()
        analysis = analyze_local(row["title"], row["company"], row["description"])
        latencies.append((time.perf_counter() - started) * 1000)
        try:
            JobAnalysis.model_validate(analysis.model_dump())
            valid += 1
        except Exception:
            pass
        if analysis.role_type == row["role_type"]:
            role_hits += 1

        predicted = _norm(analysis.skills)
        expected = _norm(row["skills"])
        true_positive = len(predicted & expected)
        precision = true_positive / len(predicted) if predicted else 0.0
        recall = true_positive / len(expected) if expected else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        precision_scores.append(precision)
        recall_scores.append(recall)
        f1_scores.append(f1)

    results = {
        "dataset_size": len(dataset),
        "schema_validity_pct": round(100.0 * valid / len(dataset), 2),
        "skill_precision": round(statistics.mean(precision_scores), 4),
        "skill_recall": round(statistics.mean(recall_scores), 4),
        "skill_f1": round(statistics.mean(f1_scores), 4),
        "role_accuracy": round(role_hits / len(dataset), 4),
        "latency_p50_ms": round(percentile(latencies, 0.50), 3),
        "latency_p95_ms": round(percentile(latencies, 0.95), 3),
        "engine": "local",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "notes": "Local deterministic analyzer on the labeled internship set. OpenAI is optional and not required for this benchmark.",
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    if results["schema_validity_pct"] < 100:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
