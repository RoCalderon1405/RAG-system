---
name: explain-diff
description: Walk the owner through uncommitted changes so they understand every line before committing. Use on /explain-diff.
disable-model-invocation: true
---

1. Run `git diff` and `git diff --staged`.
2. Group the changes by purpose. For each group explain: what it does, why it is written this way, what would break without it.
3. Point out any line that is clever, risky or non-obvious, and any missing test.
4. Ask the owner 3 short questions about the change (one "what", one "why", one "what if"). Wait for answers and correct gently.
5. Suggest a conventional commit message; the owner confirms or edits it.
