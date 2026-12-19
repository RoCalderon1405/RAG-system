---
paths:
  - "evals/**"
  - "backend/app/rag/**"
---

# Evaluation and RAG rules

- Golden dataset: `evals/datasets/golden_vN.jsonl`, fields `id, question, reference_answer, reference_contexts, question_type, difficulty`.
  Never edit a released version; create `golden_vN+1` and sync it to a LangSmith dataset with the same name.
- Include unanswerable questions; the expected answer is a refusal ("I don't know based on the documents").
- Metrics (Ragas 0.4.x, collections API): context_precision, context_recall, faithfulness, answer_relevancy, plus custom refusal_accuracy and numeric_accuracy (every number in the answer, with unit and year, appears in a cited chunk). Track latency p95 and cost per query.
- Golden set mix: ~40% single-edition facts from tables, ~20% edition comparisons, ~20% cross-report (STEO vs AEO), ~10% narrative "why", ~10% unanswerable.
- Thresholds live in `evals/thresholds.yaml`. Never lower one to pass CI; explain the regression instead.
- `make eval` logs a LangSmith experiment named `<git-short-sha>-<change>` and writes `evals/reports/<sha>.json`.
- One variable per experiment (chunk size, top-k, reranker, model, prompt version). Record the result in the README table.
- When a score drops: list the 5 lowest examples, open their traces, decide retrieval vs generation failure, then fix.
- Eval code calls the same pipeline as the API (`services.answer_question`), never a copy.
