---
name: tool-tour
description: Guided tour of a tool with a web UI (LangSmith, OpenAI or Anthropic console, GitHub Actions, Railway, Fly.io, AWS). Use on /tool-tour <tool>.
disable-model-invocation: true
---

Give a tour of $ARGUMENTS for this project. Check the tool's current documentation first; UIs change often.

1. Why we use it in this project (2 sentences).
2. Setup steps: account, keys, environment variables (names only, never values), free-tier limits, a spend limit if it costs money.
3. Where to click: the 3-5 screens that matter, in order.
4. The values to read on each screen, what each means, and what a healthy value looks like for this project.
   For LangSmith always cover: trace tree and run types, retriever documents, LLM inputs/outputs, latency per run,
   tokens and cost per trace, metadata/tags (git_commit, prompt_version), feedback, dashboards (latency p50/p99, error rate),
   datasets and experiment comparison.
5. A 5-minute exercise the owner does now in the UI, with what they should find.
6. One debugging workflow using the tool (e.g. low faithfulness → lowest examples → their traces → retrieval or generation?).
7. Ask the owner to write the key values into `docs/learning-log.md`.
