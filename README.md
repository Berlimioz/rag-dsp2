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
