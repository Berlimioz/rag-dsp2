# RAG DSP2

## Goal

A RAG API over the French transposition of the DSP2 directive: ask a question in
plain language, get an answer with citations down to the exact article.

This is a learning project, and the goal shapes the priorities: the point is to
build a production chain by hand — typed API, structured LLM output, per-request
cost accounting, explicit failure handling, containers, CI — rather than to ship
a product. Shortcuts are taken on the business side (balances are hardcoded), never
on the plumbing.

## Current state

The retrieval half does not exist yet. What is built is the API skeleton and one
real LLM endpoint, both covered by tests and CI.

| Endpoint | Status |
|---|---|
| `GET /health` | works — returns `{"status": "ok"}` |
| `POST /v1/extract` | works end to end, see below |
| `POST /v1/documents` | **validation only** — returns a hardcoded `id`, persists nothing |

Not started yet, despite what `compose.yaml` suggests: there is **no database access
anywhere in the code**. The `pgvector/pgvector:pg17` service is declared in compose for
the next step, but nothing connects to it. No embeddings, no retrieval, no citations.

### What `POST /v1/extract` does

It turns a free-form payment email into a validated transfer order:

1. takes `raw_text` (Pydantic rejects anything under 50 characters **before** any
   token is spent),
2. asks Claude for a structured answer via `messages.parse` with `output_format`,
   so beneficiary, IBAN, amount and due date come back typed rather than parsed
   out of prose,
3. checks the amount against an in-memory balance table — four fake IBANs, no
   banking integration of any kind,
4. returns the order, the token usage, and the cost of the request in USD.

A business-negative answer stays a `200`: an insufficient balance is a valid
result, not a failure.

### How LLM failures are mapped

Every Anthropic SDK error is translated into a deliberate HTTP status instead of
surfacing as an opaque `500`:

| SDK error | HTTP |
|---|---|
| `RateLimitError` | `429`, relaying `Retry-After` when the API sends one |
| `APITimeoutError` | `504` |
| `APIConnectionError` | `502` |
| `InternalServerError` (so `OverloadedError` / 529 too) | `502` |

## The corpus

The corpus is the two acts themselves, in French, straight from EUR-Lex:

| CELEX | Act | Cited as |
|---|---|---|
| `32015L2366` | Directive (UE) 2015/2366 — the DSP2 itself | `DSP2` |
| `32018R0389` | Delegated regulation (UE) 2018/389 — strong customer authentication | `RTS-SCA` |

```
uv run python scripts/fetch_corpus.py      # downloads both into data/corpus/
uv run python scripts/parse_corpus.py      # prints what the parse found
```

`data/` is gitignored: the corpus is public and re-downloadable, so it stays out
of the repository.

### What the parse produces

EUR-Lex serves XHTML whose `id` attributes mirror the legal structure, so the
parse can follow the act rather than guess at it. One `CorpusUnit`
(`schemas/corpus.py`) comes out per **article**, **recital** and **annex**,
carrying what a citation needs: a stable reference (`DSP2-art-97`), the heading,
and the breadcrumb of titles, chapters and sections it sits under.

| | recitals | articles | annexes | characters |
|---|---|---|---|---|
| DSP2 | 113 | 117 | 2 | 332 637 |
| RTS-SCA | 30 | 38 | 1 | 80 832 |

Articles are kept whole and **not** split here: the median article is ~1 300
characters, so most of them already fit in one chunk, and the chunker only has a
long tail to deal with (article 4, the definitions, is 12 000).

### What the parse undoes

The Official Journal converter is a typesetter, not a semantic encoder, and two
of its habits would poison the embeddings:

- **Legal lists are borderless tables** — one `<table>` per item, the leading
  cells holding the marker. They are rendered back as `a) ...` text, nested
  lists indented. A real data table is the one carrying `class="oj-table"`; that
  class is the only reliable way to tell the two apart.
- **Footnote callouts and superscripts sit inline** — `(28)` anchors are dropped
  (they point at a bibliography, never at an answer), and
  `n<span class="oj-super">o</span> 1093/2010` is glued back into `n° 1093/2010`
  instead of coming out as `n o 1093/2010`.

No-break spaces and curly apostrophes are normalised too, the latter because
Postgres' `french` text-search configuration only strips the ASCII one — and
the directive and the regulation do not use the same apostrophe.

`tests/test_ingestion.py` pins both layers: a committed miniature of the real
markup (`tests/fixtures/mini_act.xhtml`) for the rules, and the downloaded
corpus — skipped when absent — for the counts above.

## Stack

**In use today:** FastAPI, Pydantic and pydantic-settings, the Anthropic Python
SDK, uv for dependencies, Docker and docker compose, GitHub Actions.

**Declared, not wired yet:** PostgreSQL 17 + pgvector.

## Getting started

An Anthropic API key is required — the application refuses to start without one.

```
cp .env.template .env
```

Then put your key in `.env`. The file is gitignored and never enters the image.

### With Docker

```
docker compose up
```

The API answers on `http://localhost:8001` (health: `/health`, interactive docs:
`/docs`). `compose.yaml` passes `ANTHROPIC_API_KEY` into the container explicitly,
so a missing key fails immediately with a message naming it, rather than starting
a container that crashes on a validation error.

The `db` service starts alongside, but the API does not use it yet.

### Without Docker

```
uv sync
uv run uvicorn rag_dsp2.main:app --reload
```

The API answers on `http://localhost:8000`. Here pydantic-settings reads `.env`
from the working directory.

## Tests

```
uv run pytest
```

13 tests, no network access: `tests/test_extract.py` replaces the Anthropic client
and the settings through `app.dependency_overrides`, and `tests/test_api.py` builds
its `TestClient` without entering it as a context manager, so the `lifespan` — and
the API key it would require — never runs. **No key is needed to run the suite.**

## CI

GitHub Actions runs on every push and pull request targeting `master`
(`.github/workflows/ci.yml`): `ruff check`, then the test suite, on Python 3.12
pinned by `.python-version`.

No secret is configured, and none is needed, for the reason above.

`ruff format --check` is deliberately absent from the pipeline: the code is not
formatter-clean yet, so adding it would turn CI red on style alone.

## Layout

```
src/rag_dsp2/
  api/        routers, routes and dependency aliases
  core/       settings, validated at startup
  db/         SQLAlchemy models and session
  ingestion/  the corpus parser — XHTML in, citable units out
  llm/        Anthropic client and cost table
  schemas/    Pydantic models — the API contract
  services/   business logic and error translation
tests/        the test suite
scripts/      standalone learning scripts, not part of the API
```

`scripts/` holds the exploratory scripts written while learning the SDK — plain
calls, streaming, tool use, routing. They run on their own and are kept on purpose
as a trace of the steps; the API does not import them.

## Next steps

1. `/chat` endpoint — brings in the first database access of the project.
2. Real persistence for `POST /v1/documents`.
3. Embeddings and vector search on pgvector.
4. Answers with citations down to the article — the actual goal.
