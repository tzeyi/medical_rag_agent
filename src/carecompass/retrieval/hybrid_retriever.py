"""Hybrid retriever over the knowledge base (BM25 + kNN, fused with RRF)."""

from langchain_core.retrievers import BaseRetriever
from langchain_elasticsearch import DenseVectorStrategy, ElasticsearchStore

from carecompass.config import get_settings
from carecompass.llm import get_embeddings


def get_retriever(k: int | None = None) -> BaseRetriever:
    """Return a retriever over the `kb_current` alias, so re-indexing never changes this code."""
    s = get_settings()

    store = ElasticsearchStore(
        es_url=s.es_url,
        index_name=s.es_index_alias,  # alias, not the real index name
        embedding=get_embeddings(),
        strategy=DenseVectorStrategy(hybrid=True),
    )

    return store.as_retriever(search_kwargs={"k": k or s.rerank_top_n})
