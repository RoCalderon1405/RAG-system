---
author: RoCalderon1405
branch: feat/phase-0-foundations
status: in-progress
---
# Phase 0: Foundations

## Intent
A walking skeleton: an API that starts, reaches its database, has tests and runs CI.

## Scope
FastAPI, Postgres with pgvector, Redis, tooling, CI, ADRs 0001-0002.
The worker moves to Phase 1 and the frontend to Phase 6.
The owner writes the code with guidance.

## Checklist
- [x] uv project and dependencies (proof: `uv run` imports the app and its libraries)
- [x] `/health` endpoint (proof: request returns 200 and `{"status":"ok"}`)
- [x] Settings and `.env.example` (proof: app starts reading them)
- [x] `/health` test (proof: `uv run pytest` passes)
- [x] Compose with Postgres and Redis, plus Makefile (proof: `make up`, services healthy)
- [x] CI (proof: green run on the pull request, reported by the owner)
- [x] ADRs 0001-0002 (proof: files in `docs/adr/`, accepted by the owner)
- [ ] Review of the whole branch before merge (proof: review panel recorded)

## Evidence
- 2026-12-19: `uv run python` with `TestClient` returned `200 {'status': 'ok'}` for `/health`.
- 2026-12-19: `uv run pytest` 1 passed; `mypy app tests` and `ruff check` clean.

- 2026-12-19: review had no blocking findings; its 6 minor ones are fixed. 4 tests passed; mypy, ruff check and format clean.
- 2026-12-21: `docker compose up -d --wait` left both services healthy; a pgvector distance query and Redis `PING` answered; a second start was clean; the extension survived a stop and start. The owner ran `make up` and `make down`.
- 2026-12-21: 4 tests passed; ruff check, format and mypy clean.
- Out of scope per the spec: pre-commit hooks and the API container.

## Next
1. Editor still reports `import-not-found` for `app.main` when mypy runs from the repo root; CLI from `backend/` is clean.
2. Review the branch, fix real findings, merge the pull request, then set the current phase to 1 in `CLAUDE.md`.
