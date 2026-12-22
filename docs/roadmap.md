# Roadmap

| Phase | Scope | Done when |
|---|---|---|
| 0. Foundations | Monorepo, API skeleton, local Postgres + pgvector and Redis, one-command checks, CI | Checks pass on a clean machine |
| 1. Ingestion | Corpus download, PDF and table parsing, chunks with edition metadata, embeddings, background worker | A report goes in and its chunks can be searched |
| 2. Question answering | Vector retrieval, grounded prompt with citations, streaming `/chat` endpoint | `/chat` streams a cited answer |
| 3. Evaluation | Versioned golden dataset, Ragas metrics, LangSmith experiments, thresholds | `make eval` reports a baseline |
| 4. Retrieval quality | Vector + BM25 with rank fusion, reranker, query rewriting | Each change is measured against the baseline |
| 5. Agent | LangGraph flow: route, retrieve, grade, generate, grounding check | Runs are traced and scores hold |
| 6. Interface | React chat, citations panel, upload page, feedback, rate limiting | The full flow works in the browser |
| 7. Deployment | Hosted demo, evaluation gate in CI, results and architecture docs | Public demo is live |

Target for the public demo: January 2027.

Later: infrastructure as code on AWS, and a second golden dataset built from user feedback.
