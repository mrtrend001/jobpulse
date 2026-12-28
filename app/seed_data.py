"""Representative internship postings used to seed an empty database."""

from __future__ import annotations

SEED_JOBS: list[dict[str, str]] = [
    {
        "external_id": "seed:stripe:backend-intern",
        "source": "seed",
        "company": "Stripe",
        "title": "Software Engineering Intern, Backend",
        "location": "South San Francisco, CA",
        "url": "https://stripe.com/jobs",
        "description": (
            "Stripe is looking for a Software Engineering Intern to join our backend platform team. "
            "You will design and ship APIs in Ruby and Java, work with PostgreSQL and Redis, and help "
            "operate services on AWS. The internship emphasizes distributed systems, REST APIs, and "
            "strong fundamentals in algorithms and data structures. We offer visa sponsorship for "
            "qualifying candidates. Experience with Git, Docker, and CI/CD is a plus."
        ),
    },
    {
        "external_id": "seed:discord:backend-intern",
        "source": "seed",
        "company": "Discord",
        "title": "Backend Engineering Intern",
        "location": "San Francisco, CA",
        "url": "https://discord.com/jobs",
        "description": (
            "Join Discord as a Backend Engineering Intern. You will build low-latency services in "
            "Python and Rust, use PostgreSQL and Kafka, and collaborate on real-time messaging "
            "infrastructure. We look for comfort with Linux, Docker, and distributed systems. "
            "This internship does not provide visa sponsorship."
        ),
    },
    {
        "external_id": "seed:coinbase:platform-intern",
        "source": "seed",
        "company": "Coinbase",
        "title": "Software Engineer Intern, Platform",
        "location": "Remote, US",
        "url": "https://www.coinbase.com/careers",
        "description": (
            "Coinbase Platform is hiring a Software Engineer Intern. Interns write Go and Java "
            "services, design REST and gRPC APIs, and improve reliability of custody and trading "
            "systems. You will use Kubernetes, AWS, and Terraform. Coursework in algorithms and "
            "distributed systems is expected. Visa sponsorship is available for this role."
        ),
    },
    {
        "external_id": "seed:databricks:swe-intern",
        "source": "seed",
        "company": "Databricks",
        "title": "Software Engineering Intern",
        "location": "Mountain View, CA",
        "url": "https://www.databricks.com/company/careers",
        "description": (
            "Databricks Software Engineering Interns work on the lakehouse platform. You will write "
            "Scala, Java, or Python, contribute to Spark internals, and improve query performance. "
            "The team uses Git, Linux, and CI/CD. Strong data structures and algorithms are required. "
            "We will sponsor visas for exceptional interns."
        ),
    },
    {
        "external_id": "seed:figma:swe-intern",
        "source": "seed",
        "company": "Figma",
        "title": "Software Engineer Intern, Full Stack",
        "location": "San Francisco, CA",
        "url": "https://www.figma.com/careers",
        "description": (
            "Figma is hiring a Full Stack Software Engineer Intern. You will ship product features "
            "with TypeScript, React, and Node.js, and collaborate with design on editor performance. "
            "The stack includes PostgreSQL, Redis, and AWS. We value Git, system design, and clear "
            "communication. Sponsorship available for eligible students."
        ),
    },
    {
        "external_id": "seed:cloudflare:systems-intern",
        "source": "seed",
        "company": "Cloudflare",
        "title": "Systems Engineering Intern",
        "location": "Austin, TX",
        "url": "https://www.cloudflare.com/careers",
        "description": (
            "Cloudflare Systems Engineering Interns work close to the network edge. You will write "
            "Go and Rust, debug Linux services, and help operate a global anycast platform. "
            "Familiarity with Docker, Kubernetes, and distributed systems is helpful. "
            "This role is unable to sponsor visas."
        ),
    },
    {
        "external_id": "seed:airbnb:swe-intern",
        "source": "seed",
        "company": "Airbnb",
        "title": "Software Engineering Intern",
        "location": "San Francisco, CA",
        "url": "https://careers.airbnb.com",
        "description": (
            "Airbnb Software Engineering Interns build guest and host experiences. You will work "
            "across Java services and React frontends, design REST APIs, and query MySQL. "
            "The team practices CI/CD and code review in Git. We offer visa sponsorship."
        ),
    },
    {
        "external_id": "seed:robinhood:swe-intern",
        "source": "seed",
        "company": "Robinhood",
        "title": "Software Engineer Intern",
        "location": "Menlo Park, CA",
        "url": "https://careers.robinhood.com",
        "description": (
            "Robinhood is hiring Software Engineer Interns for brokerage infrastructure. You will "
            "build backend services in Python and Go, use PostgreSQL and Kafka, and improve "
            "reliability of order flow. Algorithms, data structures, and Linux are important. "
            "Visa sponsorship available."
        ),
    },
    {
        "external_id": "seed:scaleai:swe-intern",
        "source": "seed",
        "company": "Scale AI",
        "title": "Software Engineering Intern",
        "location": "San Francisco, CA",
        "url": "https://scale.com/careers",
        "description": (
            "Scale AI Software Engineering Interns build the data engine behind frontier models. "
            "You will write Python and TypeScript services, design REST APIs, and work with "
            "PostgreSQL and AWS. Docker and Git are part of the daily workflow. "
            "We sponsor visas for qualified interns."
        ),
    },
    {
        "external_id": "seed:scaleai:ml-intern",
        "source": "seed",
        "company": "Scale AI",
        "title": "Machine Learning Research Intern",
        "location": "San Francisco, CA",
        "url": "https://scale.com/careers",
        "description": (
            "The Machine Learning Research Intern will train and evaluate models for data quality. "
            "You will use Python, PyTorch, NumPy, and Pandas, and experiment with LLMs, transformers, "
            "and retrieval-augmented generation. Deep learning research experience is expected. "
            "Visa sponsorship is available."
        ),
    },
    {
        "external_id": "seed:databricks:ds-intern",
        "source": "seed",
        "company": "Databricks",
        "title": "Data Science Intern",
        "location": "San Francisco, CA",
        "url": "https://www.databricks.com/company/careers",
        "description": (
            "Databricks Data Science Interns analyze product usage and build models that guide "
            "roadmap decisions. You will use Python, SQL, Pandas, Spark, and scikit-learn. "
            "The role blends analytics, machine learning, and clear written communication. "
            "We will sponsor visas."
        ),
    },
    {
        "external_id": "seed:figma:security-intern",
        "source": "seed",
        "company": "Figma",
        "title": "Security Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://www.figma.com/careers",
        "description": (
            "Figma Security Engineer Interns help protect the collaborative design platform. "
            "You will review application security issues, work with OAuth and cryptography, "
            "and write Python tooling. Linux and Git experience is useful. "
            "This internship does not sponsor visas."
        ),
    },
    {
        "external_id": "seed:cloudflare:security-intern",
        "source": "seed",
        "company": "Cloudflare",
        "title": "Security Intern",
        "location": "Lisbon, Portugal",
        "url": "https://www.cloudflare.com/careers",
        "description": (
            "Cloudflare Security Interns work on application security and abuse detection. "
            "You will investigate threats, write Go or Python tools, and learn how a global "
            "edge network is defended. Familiarity with Linux and cryptography is a plus. "
            "Visa sponsorship available for this location."
        ),
    },
    {
        "external_id": "seed:asana:swe-intern",
        "source": "seed",
        "company": "Asana",
        "title": "Software Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://asana.com/jobs",
        "description": (
            "Asana Software Engineer Interns ship product features used by teams worldwide. "
            "You will work in TypeScript and React on the frontend and Python services on the "
            "backend, using PostgreSQL and AWS. The role is full-stack and collaborative. "
            "We offer visa sponsorship."
        ),
    },
    {
        "external_id": "seed:datadog:swe-intern",
        "source": "seed",
        "company": "Datadog",
        "title": "Software Engineering Intern",
        "location": "New York, NY",
        "url": "https://careers.datadoghq.com",
        "description": (
            "Datadog Software Engineering Interns build observability products. You will write "
            "Go and Java services, work with Kafka and Kubernetes, and improve query APIs. "
            "Distributed systems and algorithms coursework is expected. "
            "Visa sponsorship is available."
        ),
    },
    {
        "external_id": "seed:brex:swe-intern",
        "source": "seed",
        "company": "Brex",
        "title": "Software Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://www.brex.com/careers",
        "description": (
            "Brex Software Engineer Interns build financial infrastructure for startups. "
            "You will develop backend services in Kotlin or Python, design REST APIs, and "
            "work with PostgreSQL. Docker, Git, and CI/CD are part of the stack. "
            "We will sponsor visas for eligible candidates."
        ),
    },
    {
        "external_id": "seed:lyft:ds-intern",
        "source": "seed",
        "company": "Lyft",
        "title": "Data Science Intern, Algorithms",
        "location": "San Francisco, CA",
        "url": "https://www.lyft.com/careers",
        "description": (
            "Lyft Data Science Interns work on marketplace algorithms. You will use Python, SQL, "
            "Pandas, and machine learning to improve matching and pricing. Experiment design and "
            "clear communication matter. Sponsorship available."
        ),
    },
    {
        "external_id": "seed:duolingo:ai-intern",
        "source": "seed",
        "company": "Duolingo",
        "title": "AI Research Intern",
        "location": "Pittsburgh, PA",
        "url": "https://careers.duolingo.com",
        "description": (
            "Duolingo AI Research Interns improve learning models. You will work with Python, "
            "PyTorch, NLP, transformers, and LLMs to personalize lessons. Deep learning research "
            "experience is required. This PhD internship can provide visa sponsorship."
        ),
    },
    {
        "external_id": "seed:palantir:fdse-intern",
        "source": "seed",
        "company": "Palantir",
        "title": "Forward Deployed Software Engineer, Internship",
        "location": "New York, NY",
        "url": "https://www.palantir.com/careers",
        "description": (
            "Palantir Forward Deployed Software Engineer Interns work with customers to ship "
            "software on real data. You will write Python, Java, or TypeScript, build APIs, "
            "and reason about system design. Git and Linux are expected. "
            "Visa sponsorship is available for US roles."
        ),
    },
    {
        "external_id": "seed:instacart:mle-intern",
        "source": "seed",
        "company": "Instacart",
        "title": "Machine Learning Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://instacart.careers",
        "description": (
            "Instacart Machine Learning Engineer Interns productionize ranking and demand models. "
            "You will use Python, PyTorch, Spark, and AWS, and partner with backend engineers on "
            "feature pipelines. Machine learning and SQL skills are required. "
            "We sponsor visas."
        ),
    },
    {
        "external_id": "seed:mongodb:swe-intern",
        "source": "seed",
        "company": "MongoDB",
        "title": "Software Engineer Intern",
        "location": "New York, NY",
        "url": "https://www.mongodb.com/careers",
        "description": (
            "MongoDB Software Engineer Interns work on the database and cloud control plane. "
            "You will write C++, Go, or Java, study distributed systems, and improve reliability. "
            "Algorithms, data structures, and Linux are important. Visa sponsorship available."
        ),
    },
    {
        "external_id": "seed:anthropic:re-intern",
        "source": "seed",
        "company": "Anthropic",
        "title": "Research Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://www.anthropic.com/careers",
        "description": (
            "Anthropic Research Engineer Interns help train and evaluate large language models. "
            "You will use Python, PyTorch, distributed systems, and careful experiment design. "
            "Experience with transformers, LLMs, and Linux clusters is valued. "
            "Visa sponsorship is available for this internship."
        ),
    },
    {
        "external_id": "seed:vercel:swe-intern",
        "source": "seed",
        "company": "Vercel",
        "title": "Software Engineer Intern",
        "location": "Remote, US",
        "url": "https://vercel.com/careers",
        "description": (
            "Vercel Software Engineer Interns work on the frontend cloud. You will write "
            "TypeScript, contribute to Next.js tooling, and improve developer workflows. "
            "The role spans React, Node.js, and edge infrastructure. Git and CI/CD are daily tools. "
            "This remote internship does not sponsor visas."
        ),
    },
    {
        "external_id": "seed:dropbox:backend-intern",
        "source": "seed",
        "company": "Dropbox",
        "title": "Backend Software Engineer Intern",
        "location": "San Francisco, CA",
        "url": "https://jobs.dropbox.com",
        "description": (
            "Dropbox Backend Software Engineer Interns work on sync and storage services. "
            "You will write Go and Python, use MySQL and Redis, and reason about distributed "
            "systems at scale. Docker, Kubernetes, and AWS appear throughout the stack. "
            "We offer visa sponsorship."
        ),
    },
]
