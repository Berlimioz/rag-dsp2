FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /app
COPY  pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
EXPOSE 8000
CMD ["uv", "run", "uvicorn", "rag_dsp2.main:app", "--host", "0.0.0.0", "--port", "8000"]
