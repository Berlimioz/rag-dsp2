# RAG DSP2

## What is it?

A RAG API over French DSP2 regulatory documents: ask a question, get an answer with citations to the exact source articles.

## Stack

This application uses FastAPI + Pydantic, PostgreSQL 17 + pgvector, and is containerized with Docker and docker compose. Dependencies handled by uv.

## How to launch

Starts the API and the database:
```
docker compose up
```

The API responds on `http://localhost:8001` (health: /health, interactive doc: /docs)

## Tests

Tests are run locally, not on the Docker container.

```
uv run pytest
```

## CI

GitHub Actions runs on every push and pull request targeting `master`
(`.github/workflows/ci.yml`): lint with `ruff check`, then the test suite.

No secret is needed. The suite never reaches the network: `tests/test_extract.py`
replaces the Anthropic client and the settings through `app.dependency_overrides`,
and `tests/test_api.py` builds its `TestClient` without entering it as a context
manager, so the `lifespan` — and the API key it would require — never runs.

`ruff format --check` is deliberately absent from the pipeline: the code is not
formatter-clean yet, so adding it would turn CI red on style alone.
