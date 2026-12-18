from langchain_core.documents import Document

from carecompass.agent.nodes.rag_answer import format_context, format_sources

DOCS = [
    Document(
        page_content="Asthma narrows airways.",
        metadata={"title": "asthma", "source_url": "https://a.gov"},
    ),
    Document(
        page_content="Wheezing is common.",
        metadata={"title": "asthma", "source_url": "https://b.gov"},
    ),
]


def test_context_is_numbered() -> None:
    assert format_context(DOCS).startswith("[1] asthma\nAsthma narrows airways.")


def test_sources_list_urls_only() -> None:
    assert format_sources(DOCS) == "[1] https://a.gov\n[2] https://b.gov"
