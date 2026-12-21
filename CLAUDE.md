# RAG System — project memory

Production RAG system (Python, FastAPI, LangGraph, pgvector, React) with a versioned golden dataset and Ragas + LangSmith evaluation.
It is the owner's portfolio project for AI Engineer roles. Deadline: demo live by 2027-01-15.
The owner is learning while building. Understanding beats speed: never produce code the owner cannot explain.

## Domain
Energy market analyst over U.S. EIA reports (public domain): Short-Term Energy Outlook (monthly, Dec 2025–Dec 2026), Annual Energy Outlook 2026, Monthly Energy Review (sections 1, 7, 9). Sources: `data/README.md`.
- Tables are parsed as structured chunks (Markdown table + caption + units), never flattened text.
- Chunk metadata: `report`, `edition` (YYYY-MM), `section`, `page`, `chunk_type` (text|table|figure_caption), `units`, `source_url`.
- "Latest" questions filter on the newest edition; comparison questions retrieve each edition named.
- Citations look like "STEO Dec 2026, p. 4, Table: Notable forecast changes". Numbers keep their unit and year.
- Every answer ends with "Based on EIA reports; forecasts are projections, not investment advice." Out-of-corpus questions get a refusal.

## Models
Local (Ollama, RTX 4050 6 GB VRAM, 16 GB RAM): `qwen3.5:4b` for generation, `nomic-embed-text` (768 dims) for embeddings. Keep Ollama's default 4K context.
Hosted API (set in `.env`): Ragas judge and the public demo. Provider chosen via config, never hardcoded.

## Current phase
Phase 0 (update this line when a phase is done). Roadmap: `docs/roadmap.md`.

## Commands
- `make setup` install everything · `make up` / `make down` run the stack · `make ingest` load `data/sample_corpus/`
- `make lint` ruff + mypy + eslint · `make test` unit + integration (no LLM calls) · `make eval` golden-set eval + gate
- Single test: `cd backend && uv run pytest tests/unit/test_x.py::test_name -x`

## Stack (changes need an ADR in `docs/adr/`)
Python 3.12 + uv · FastAPI + Pydantic v2 · LangChain 1.x + LangGraph 1.x · PostgreSQL 16 + pgvector (+ full-text BM25) · Redis + arq ·
React 19 + TS strict + Vite + TanStack Query + Tailwind/shadcn · Ragas 0.4.x + LangSmith · pytest + testcontainers · Vitest · Docker Compose · GitHub Actions · Railway/Fly.io (AWS + Terraform after launch).
Library APIs changed a lot in 2025-2026: check current docs before using an import you are unsure of.

## Architecture rules
- Layers: `api/` → `services/` → `domain/` ← `infra/`. `domain/` imports no framework.
- The RAG graph depends on protocols (`Retriever`, `LLMProvider`, `DocumentStore`), never concrete classes.
- Config only via pydantic-settings; every new variable goes into `.env.example`.
- Prompts are versioned files in `backend/app/rag/prompts/`; prompt version + git commit go into LangSmith trace metadata.
- Answers cite source chunks; insufficient context → the system says it does not know.
- Detailed rules load per folder from `.claude/rules/`.

## How we work (no vibe coding)
1. Start every phase or feature in Plan Mode: explain the concept, give 2-3 options with trade-offs, recommend one, wait for my choice.
2. Claude writes the code, including the core logic (LangGraph nodes/state/edges, retrieval + rerank, the answer prompt, `evals/run_eval.py`, thresholds), in steps under ~150 diff lines. For core logic, first explain the design in plain words and wait for the owner's go; then write it.
3. Boilerplate (scaffolding, schemas, routers, migrations, configs, fixtures, UI components) follows the same rule, without the design pause.
4. After each step, before the next one: walk through the code (what it does, why, any new library, pattern or term in 2-4 sentences) and have the owner explain the core parts back. Core logic is not committed until they can.
5. Every feature has tests. Retrieval/prompt/model changes require `make eval` and a comparison with the previous report.
6. Commits: conventional commits; suggest a message, the owner confirms.
7. If the owner asks "why?", answer before continuing. If they seem to accept changes without questions for a while, pause and offer `/explain-diff`.

## Agents
Start sessions with `claude --agent orchestrator`. The orchestrator plans and delegates to `test-writer`, `code-reviewer`, `eval-analyst` and `docs-writer` (`.claude/agents/`), one at a time.

## Web tools
The first time a phase uses a tool with a web UI (LangSmith, provider console, GitHub Actions, Railway/Fly), give a short tour: where to click, the 3-5 values that matter, what healthy looks like. Use `/tool-tour <tool>`.

## End of each phase
Update "Current phase" above, README status, and add a `docs/learning-log.md` entry: concepts, decisions, 3 likely interview questions with short answers.

## Never
- Commit secrets or `.env`; lower eval thresholds to pass CI; add frameworks outside the stack without asking; skip tests.
