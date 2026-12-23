---
name: write-tests
description: Write or extend pytest or Vitest tests for this project. Use whenever a feature, fix or refactor needs tests, for boilerplate (routers, schemas, configs, ingestion helpers) and core logic (graph, retrieval, prompt, eval script).
---

The session that wrote the code writes its tests: it knows the design and the edge cases.

1. Read the target module and its existing tests. Use the pytest markers `unit`, `integration`, `llm`, `e2e`.
2. Unit tests use fakes, no network. Integration tests use the testcontainers fixtures.
3. For core logic, first list the test cases (name + what it proves), then write them.
4. Run them from `backend/` with `uv run pytest <file> -x`, then run `make test`.
5. Prove that the important tests can fail: break the rule in the code, see the test fail, restore the code. Check with `git diff` that nothing broken is left.
6. Report pass or fail, each test in one line, and what is not covered.
