# Backend

FastAPI service for the RAG system over U.S. EIA energy reports.

Run from this folder:

```
uv sync                                  # install dependencies
uv run uvicorn app.main:app --reload     # API at http://127.0.0.1:8000/docs
uv run pytest                            # tests
uv run mypy app tests                    # type check
uv run ruff check .                      # lint
```
