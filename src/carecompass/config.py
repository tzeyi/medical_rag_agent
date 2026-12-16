"""Application settings. The ONLY module that reads environment variables.

Each field maps to an env var of the same name, upper-cased (answer_model ← ANSWER_MODEL).
Values come from the environment or `.env`. Fields without a default are required:
the app fails at startup if they're missing, instead of silently using a wrong value.
"""

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Chat LLM (model IDs depend on the provider, so they're required) ---
    llm_provider: Literal["groq", "ollama", "anthropic"] = "groq"
    answer_model: str
    fast_model: str
    llm_requests_per_second: float = 0.5  # client-side throttle for free-tier limits
    groq_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")

    # --- Embeddings ---
    embedding_provider: Literal["ollama", "voyage"] = "ollama"
    embedding_model: str = "nomic-embed-text"
    ollama_base_url: str = "http://localhost:11434"
    voyage_api_key: SecretStr = SecretStr("")

    # --- Infra ---
    es_url: str = "http://localhost:9200"
    es_index_alias: str = "kb_current"
    postgres_dsn: str = "postgresql://carecompass:carecompass@localhost:5432/carecompass"
    redis_url: str = "redis://localhost:6379/0"

    # --- LangSmith (tracing) ---
    langsmith_tracing: bool = False
    langsmith_api_key: SecretStr = SecretStr("")
    langsmith_project: str = "carecompass-dev"
    # Must match the region your LangSmith org lives in (keys are region-bound).
    # US: https://api.smith.langchain.com | EU: https://eu.api.smith.langchain.com | APAC: https://apac.api.smith.langchain.com
    langsmith_endpoint: str = "https://api.smith.langchain.com"

    # --- App behaviour ---
    kb_version: str = "v1"
    prompt_version: str = "v1"
    retrieval_top_k: int = Field(default=20, ge=1)
    rerank_top_n: int = Field(default=5, ge=1)
    min_relevance_score: float = Field(default=0.3, ge=0, le=1)
    semantic_cache_enabled: bool = False
    semantic_cache_distance: float = 0.1
    rate_limit_per_minute: int = 30
    session_secret: SecretStr = SecretStr("change-me")


def _export_langsmith_env(s: Settings) -> None:
    """The LangSmith SDK reads os.environ directly, not our Settings, so hand it the values."""
    if s.langsmith_tracing:
        os.environ["LANGSMITH_TRACING"] = "true"
        os.environ["LANGSMITH_API_KEY"] = s.langsmith_api_key.get_secret_value()
        os.environ["LANGSMITH_PROJECT"] = s.langsmith_project
        os.environ["LANGSMITH_ENDPOINT"] = s.langsmith_endpoint


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    _export_langsmith_env(s)  # runs once: lru_cache means Settings is built once per process
    return s
