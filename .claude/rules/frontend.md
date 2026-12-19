---
paths:
  - "frontend/**"
---

# Frontend rules

- TypeScript strict; no `any`. Types for API responses generated from FastAPI's OpenAPI schema (`openapi-typescript`).
- Structure by feature: `src/features/chat`, `src/features/documents`, shared code in `src/lib`.
- Server state with TanStack Query; local UI state with React state. No global store unless needed.
- Chat streaming via SSE (`EventSource` or fetch stream); show tokens as they arrive; handle abort and errors.
- Each answer shows its citations; clicking one shows the source chunk.
- Feedback buttons send the run id + score to the backend, which forwards to LangSmith.
- Components: shadcn/ui + Tailwind; accessible labels on every control; keyboard usable.
- Tests: Vitest + Testing Library for components and hooks; one Playwright smoke test for the chat flow.
