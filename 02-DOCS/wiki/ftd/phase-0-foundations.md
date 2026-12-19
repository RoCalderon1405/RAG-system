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
- [ ] Compose with api, Postgres, Redis, plus Makefile (proof: `make up`, services healthy)
- [ ] pre-commit and CI (proof: green run on GitHub)
- [ ] ADRs 0001-0002 (proof: files in `docs/adr/`)

## Evidence
- 2026-12-19: `uv run python` with `TestClient` returned `200 {'status': 'ok'}` for `/health`.
- 2026-12-19: `uv run pytest` 1 passed; `mypy app tests` and `ruff check` clean.

- 2026-12-19: review had no blocking findings; its 6 minor ones are fixed. 4 tests passed; mypy, ruff check and format clean.

## Next
1. Editor still reports `import-not-found` for `app.main` when mypy runs from the repo root; CLI from `backend/` is clean.
2. Compose (api, Postgres, Redis) and Makefile. Needs Docker Desktop running and `make` installed.
From here the agent writes the boilerplate and explains it.
