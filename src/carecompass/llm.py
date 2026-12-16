"""LLM and embedding factories. The rest of the app never imports a vendor class directly."""

from functools import lru_cache
from typing import Literal

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama, OllamaEmbeddings

from carecompass.config import get_settings


def get_chat_model(kind: Literal["answer", "fast"] = "answer") -> BaseChatModel:
    s = get_settings()
    model = s.answer_model if kind == "answer" else s.fast_model
    if s.llm_provider == "groq":
        return ChatGroq(
            model_name=model,
            api_key=s.groq_api_key.get_secret_value(),
            temperature=0.0,
            max_retries=2,
            rate_limiter=_rate_limiter(),
        )
    else:
        # Default to Ollama
        return ChatOllama(
            model="qwen3.8:latest",
            base_url=s.ollama_base_url,
            temperature=0.0,
            max_retries=2,
            rate_limiter=_rate_limiter(),
        )


@lru_cache
def _rate_limiter() -> InMemoryRateLimiter:
    s = get_settings()
    return InMemoryRateLimiter(requests_per_second=s.llm_requests_per_second)


def get_embeddings() -> Embeddings:
    return OllamaEmbeddings(
        model="nomic-embed-text:latest",
        base_url=get_settings().ollama_base_url,
    )
