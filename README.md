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

> Not medical advice. Uses public, non-PHI data and synthetic records only.
