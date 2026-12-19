---
paths:
  - "backend/**/*.py"
---

# Backend rules

- Python 3.12, full type hints, `mypy --strict` clean. No `Any` without a comment saying why.
- Async all the way for I/O (DB, HTTP, LLM). Never call blocking code inside an async route.
- FastAPI: routers only translate HTTP ↔ service calls; no business logic in routers. Dependencies via `Depends`.
- Pydantic v2 models for every request/response; separate API schemas from domain models.
- Errors: raise domain exceptions in `services/`, map them to HTTP errors in one exception handler.
- Logging: structlog, JSON, include `request_id`. Never log API keys or full documents.
- Database: SQLAlchemy 2 async sessions, Alembic migration for every schema change, HNSW index on embeddings.
- LLM calls: timeouts and retries with backoff; token usage recorded; traced in LangSmith.
- Tests: `tests/unit` uses fakes (no network); `tests/integration` uses testcontainers. Mark with `@pytest.mark.unit|integration|llm|e2e`.
- Naming: snake_case modules, verbs for services (`answer_question`), nouns for domain models.
