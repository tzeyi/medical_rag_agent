# CareCompass 🏥

A customer-facing healthcare RAG + agent assistant for a fictional hospital
It's a hands-on learning project for building production-grade GenAI systems.

**Stack:** LangChain · LangGraph (Postgres memory) · Groq-hosted Llama (swappable to local Ollama or Claude) · Ollama embeddings · Elasticsearch (hybrid search) · Redis (semantic cache) ·
FastAPI · Chainlit · Nginx · LangSmith (tracing + evals) · Docker Compose

- 📚 [Data sources](docs/DATA_SOURCES.md)
- 📝 [Progress and decisions](docs/PROGRESS.md)

## Quick start
```bash
cp .env.example .env            # add API keys
uv sync --all-extras
docker compose -f infra/docker-compose.yml up -d es postgres redis
uv run pytest -q
```

## Before committing
```bash
uv run ruff check . --fix   # lint (auto-fixes what it can)
uv run ruff format .        # format
uv run mypy                 # type check
uv run pytest -v            # tests
```
pre-commit also runs ruff on every `git commit` (first time only: `uv run pre-commit install`).

> Not medical advice. Uses public, non-PHI data and synthetic records only.
