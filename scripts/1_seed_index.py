"""Seed a small knowledge base for Phase 1 (replaced in Phase 2)."""

import time
from pathlib import Path

import httpx
import trafilatura
from langchain_core.documents import Document
from langchain_elasticsearch import DenseVectorStrategy, ElasticsearchStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from carecompass.config import get_settings
from carecompass.llm import get_embeddings

MEDLINEPLUS_TOPICS = [
    "diabetestype2",
    "highbloodpressure",
    "asthma",
    "flu",
    "copd",
    "heartfailure",
    "depression",
    "cholesterol",
    "backpain",
    "covid19",
]


def load_medlineplus() -> list[Document]:
    docs = []
    for topic in MEDLINEPLUS_TOPICS:
        url = f"https://medlineplus.gov/{topic}.html"
        html = httpx.get(url, follow_redirects=True, timeout=20).text
        text = trafilatura.extract(html)  # extract only main text, ommit ads, footers, header, etc

        if not text:
            print(f"skip (no text): {url}")
            continue

        docs.append(
            Document(
                page_content=text,
                metadata={"source_url": url, "title": topic, "doc_type": "health_topic"},
            )
        )
        time.sleep(1)  # 1 request per second

    return docs


def load_sample_clinic_faq() -> Document:
    path = Path("data/sample/clinic_faq.md")
    return Document(
        page_content=path.read_text(),
        metadata={
            "source_url": str(path),
            "title": "Northwind Health FAQ",
            "doc_type": "clinic_policy_faq",
        },
    )


if __name__ == "__main__":
    s = get_settings()
    docs = [*load_medlineplus(), load_sample_clinic_faq()]

    # Split into chunks for embedding and indexing
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(docs)

    print(f"{len(docs)} docs → {len(chunks)} chunks")
    print(chunks[0].metadata, chunks[0].page_content[:200])

    # Index kb_seed
    store = ElasticsearchStore(
        es_url=s.es_url,
        index_name="kb_seed",
        embedding=get_embeddings(),
        strategy=DenseVectorStrategy(hybrid=True),  # BM25 + kNN fused with RRF
    )

    store.add_documents(chunks)
    store.client.indices.put_alias(index="kb_seed", name=s.es_index_alias)
