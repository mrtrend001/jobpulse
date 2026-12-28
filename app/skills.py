"""Canonical skill taxonomy used by the local analyzer and matcher."""

from __future__ import annotations

import re

# Canonical name -> aliases. Matching is case-insensitive and word-aware.
SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "Python": ("python",),
    "Java": ("java",),
    "JavaScript": ("javascript",),
    "TypeScript": ("typescript",),
    "Go": ("golang",),
    "Rust": ("rust",),
    "C++": ("c++", "cpp"),
    "C#": ("c#", "csharp"),
    "Ruby": ("ruby",),
    "Kotlin": ("kotlin",),
    "Swift": ("swift",),
    "Scala": ("scala",),
    "SQL": ("sql",),
    "R": ("r language",),
    "React": ("react", "react.js", "reactjs"),
    "Next.js": ("next.js", "nextjs"),
    "Vue": ("vue", "vue.js"),
    "HTML": ("html",),
    "CSS": ("css",),
    "Node.js": ("node.js", "nodejs", "node"),
    "FastAPI": ("fastapi",),
    "Django": ("django",),
    "Flask": ("flask",),
    "Spring": ("spring boot", "spring framework"),
    "GraphQL": ("graphql",),
    "REST": ("rest api", "restful", "rest"),
    "gRPC": ("grpc",),
    "PostgreSQL": ("postgresql", "postgres"),
    "MySQL": ("mysql",),
    "MongoDB": ("mongodb", "mongo"),
    "Redis": ("redis",),
    "Kafka": ("kafka",),
    "Spark": ("pyspark", "apache spark"),
    "Pandas": ("pandas",),
    "NumPy": ("numpy",),
    "AWS": ("aws", "amazon web services"),
    "GCP": ("gcp", "google cloud"),
    "Azure": ("azure",),
    "Docker": ("docker",),
    "Kubernetes": ("kubernetes", "k8s"),
    "Terraform": ("terraform",),
    "Linux": ("linux",),
    "Git": ("git", "github"),
    "CI/CD": ("ci/cd", "cicd", "continuous integration"),
    "Machine Learning": ("machine learning", "ml"),
    "Deep Learning": ("deep learning",),
    "PyTorch": ("pytorch",),
    "TensorFlow": ("tensorflow",),
    "NLP": ("nlp", "natural language processing"),
    "Computer Vision": ("computer vision",),
    "LLMs": ("llm", "llms", "large language model", "large language models"),
    "Transformers": ("transformers", "transformer"),
    "scikit-learn": ("scikit-learn", "sklearn"),
    "RAG": ("rag", "retrieval augmented", "retrieval-augmented"),
    "Distributed Systems": ("distributed systems", "distributed system"),
    "Microservices": ("microservices", "microservice"),
    "System Design": ("system design",),
    "Algorithms": ("algorithms", "algorithm"),
    "Data Structures": ("data structures", "data structure"),
    "OAuth": ("oauth",),
    "Application Security": ("application security", "appsec"),
    "Cryptography": ("cryptography",),
}


def _alias_pattern(alias: str) -> re.Pattern[str]:
    escaped = re.escape(alias.strip())
    # Keep short tokens from matching inside longer words.
    return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)


_COMPILED: list[tuple[str, re.Pattern[str]]] = []
for canonical, aliases in SKILL_ALIASES.items():
    for alias in aliases:
        token = alias if alias.startswith(" ") or alias.endswith(" ") else alias
        _COMPILED.append((canonical, _alias_pattern(token)))

# Ambiguous tokens are matched case-sensitively so ordinary English does not count.
_C_PATTERN = re.compile(r"(?<![A-Za-z0-9])C(?![A-Za-z0-9+#])")
_R_PATTERN = re.compile(
    r"(?:(?:Python|SQL|Java|Scala|Matlab|MATLAB)\s*(?:,|/|or|and)\s*R\b)"
    r"|(?:\bR\s*(?:,|/|or|and)\s*(?:Python|SQL|Matlab|MATLAB))"
    r"|(?:\bin R\b)"
    r"|(?:\bR language\b)"
    r"|(?:\bR or\b)"
)
_GO_PATTERN = re.compile(r"(?<![A-Za-z0-9])Go(?![A-Za-z0-9])")
_SPARK_PATTERN = re.compile(r"(?<![A-Za-z0-9])Spark(?![A-Za-z0-9])")


def extract_skills(text: str) -> list[str]:
    haystack = f" {text or ''} "
    found: list[str] = []
    seen: set[str] = set()
    for canonical, pattern in _COMPILED:
        if canonical in seen:
            continue
        if pattern.search(haystack):
            seen.add(canonical)
            found.append(canonical)
    source = text or ""
    if "C" not in seen and _C_PATTERN.search(source):
        found.append("C")
    if "R" not in seen and _R_PATTERN.search(source):
        found.append("R")
    if "Go" not in seen and _GO_PATTERN.search(source):
        found.append("Go")
    if "Spark" not in seen and _SPARK_PATTERN.search(source):
        found.append("Spark")
    return found
