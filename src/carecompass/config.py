"""Application settings. The ONLY module that reads environment variables."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM / embeddings
    anthropic_api_key: SecretStr = SecretStr("")
    voyage_api_key: SecretStr = SecretStr("")
    answer_model: str = "claude-sonnet-5-5"
    fast_model: str = "claude-haiku-5-5"
    embedding_model: str = "voyage-3.5"

    # LangSmith
    langsmith_project: str = "carecompass-dev"

    # Infra
    es_url: str = "http://localhost:9200"
    es_index_alias: str = "kb_current"
    postgres_dsn: str = "postgresql://carecompass:carecompass@localhost:5432/carecompass"
    redis_url: str = "redis://localhost:6379/0"

    # Behaviour
    kb_version: str = "v1"
    prompt_version: str = "v1"
    retrieval_top_k: int = Field(default=20, ge=1)
    rerank_top_n: int = Field(default=5, ge=1)
    min_relevance_score: float = Field(default=0.3, ge=0, le=1)
    semantic_cache_enabled: bool = False
    semantic_cache_distance: float = 0.1
    rate_limit_per_minute: int = 30
    session_secret: SecretStr = SecretStr("change-me")


@lru_cache
def get_settings() -> Settings:
    return Settings()
