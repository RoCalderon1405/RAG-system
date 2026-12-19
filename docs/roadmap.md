# Roadmap (target: demo live 2027-01-15, applying from 2027-01-12)

| Week | Dates | Phases | Done when |
|---|---|---|---|
| 1 | Dec 19-24 | 0 Foundations · 1 Ingestion · 2 Naive RAG | A PDF goes in, `/chat` streams a cited answer, `make test` green in CI |
| 2 | Dec 26-31 | 3 Evaluation · 4 Hybrid search + reranker | Baseline and improved scores in README |
| 3 | Jan 2-8 | 5 LangGraph agent · 6 React UI + feedback | Agent traced in LangSmith, scores hold, UI works end to end |
| 4 | Jan 9-15 | 7 Deploy (Railway/Fly), CI eval gate, README, demo video | Public demo link; owner can whiteboard the system without notes |

After launch: Terraform on AWS, golden_v2 from user feedback, blog post on what moved the scores.

## Phase details
0. Monorepo, uv, Compose (postgres+pgvector, redis, api, worker, frontend), Makefile, ruff/mypy/pre-commit, CI, ADR 0001-0002, /health.
1. `make download-corpus` (`data/README.md`), ADR choosing the PDF/table parser (Docling vs pdfplumber, tested on 10 tables), text + table chunks with edition metadata, Ollama embeddings (768 dims), pgvector schema + HNSW, arq worker, idempotent hashing. Start with STEO; add MER tables in week 2.
2. Top-k retrieval, grounded prompt with citations, SSE `/chat`.
3. golden_v1 (Ragas TestsetGenerator + manual review + unanswerables), Ragas metrics, LangSmith experiments, `make eval`, thresholds.
4. Hybrid (vector + BM25, reciprocal rank fusion), reranker, query rewriting. Measure each change.
5. LangGraph: route → retrieve → grade → generate → grounding check with retry.
6. React chat, citations panel, upload page, thumbs feedback to LangSmith, basic input guardrails, auth + rate limit.
7. Deploy, eval PR comment in CI, README with results table, architecture doc, demo video.
