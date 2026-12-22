# Learning log

One entry per working day, plus a summary at the end of each phase. Written by me, in my own words.

## 2026-12-21 · Phase 0

**What I built:** the project skeleton. A monorepo prepared for backend, frontend and evaluations; today it holds the backend. A Makefile with short commands to run the project, and a Docker Compose file that starts Postgres and Redis on any machine with Docker, as long as ports 5432 and 6379 are free. The API itself runs with `uv`, not in Docker.

**What I learned (concepts):**
- Makefile: new to me, and I liked it. Short names for long commands, and CI uses the same ones I do.
- ADR (Architecture Decision Record): a short page with one decision, its alternatives and its costs.
- Vector index: without one, every search compares against all the vectors. An index such as HNSW is faster but can miss a good result.

**Decision I made and why:** one repository, for control and simplicity: it is a small project, only for me, with no microservices planned. PostgreSQL with pgvector, to keep everything in one database instead of configuring another engine.

**Web tool values I learned (GitHub Actions):** the `backend` job and its setup, lint and test steps.

**Interview questions (and my answers):**
1. Q: When would you stop using pgvector?
   A: If I measured that search is too slow for my volume even after tuning the indexes. This corpus does not need that, so another engine would only add complexity.
2. Q: Why a monorepo?
   A: More control and simplicity. I have no independent services, so separate repositories would only add coordination.
3. Q: How do you know it works on another machine?
   A: GitHub Actions creates a clean environment, installs the dependencies and runs lint and tests. It does not test Docker Compose yet.

**What confused me / to review:**
- I thought more vectors made search faster and more precise. More vectors mean more work, and more similar chunks competing with the right one.
- "Atomic" means an operation completes fully or not at all. It does not mean fast or specific.

---

## YYYY-MM-DD · Phase N

**What I built:**

**What I learned (concepts):**
-

**Decision I made and why:**

**Web tool values I learned (LangSmith, consoles…):**

**Interview questions (and my answers):**
1. Q:
   A:
2. Q:
   A:
3. Q:
   A:

**What confused me / to review:**
