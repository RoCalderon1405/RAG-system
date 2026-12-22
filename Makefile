.PHONY: setup up down download-corpus check-corpus lint format test

# Targets are added when there is something real to run
# (ingest in phase 1, eval in phase 3).

setup:
	cd backend && uv sync

up:
	docker compose up -d --wait

down:
	docker compose down

# Downloads the EIA reports to data/corpus/ and records them in data/manifest.json.
download-corpus:
	cd backend && uv run python -m app.cli.download_corpus

# Reports each file as valid, missing, different or not in the manifest.
check-corpus:
	cd backend && uv run python -m app.cli.check_corpus

lint:
	cd backend && uv run ruff check .
	cd backend && uv run ruff format --check .
	cd backend && uv run mypy app tests

format:
	cd backend && uv run ruff check --fix .
	cd backend && uv run ruff format .

# No LLM calls: the llm and e2e markers are excluded.
test:
	cd backend && uv run pytest -m "not llm and not e2e"
