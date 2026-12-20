from pathlib import Path
from typing import Any

from langchain_core.documents import Document
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from carecompass.agent.state import AgentState
from carecompass.llm import get_chat_model
from carecompass.retrieval.hybrid_retriever import get_retriever

PROMPT = (Path(__file__).parent.parent / "prompts" / "rag_answer.md").read_text()

FALLBACK = (
    "I couldn't find reliable information about that. Please call our 24/7 Nurse Line at 555-0111."
)
DISCLAIMER = (
    "_This is general information, not medical advice. "
    "For personal advice, call the Nurse Line at 555-0111._"
)


def format_context(docs: list[Document]) -> str:
    # Number each chunk so the LLM can cite it as [n]
    return "\n\n".join(
        f"[{i}] {d.metadata.get('title', '')}\n{d.page_content}" for i, d in enumerate(docs, 1)
    )


def format_sources(docs: list[Document]) -> str:
    """Group chunk numbers by URL: '[1][2][3] https://...'."""
    by_url: dict[str, list[int]] = {}
    for i, d in enumerate(docs, 1):
        by_url.setdefault(d.metadata.get("source_url", ""), []).append(i)
    return "\n".join("".join(f"[{n}]" for n in nums) + f" {url}" for url, nums in by_url.items())


def rag_answer_node(state: AgentState) -> dict[str, Any]:
    # Retrieve
    question = str(state["messages"][-1].content)
    docs = get_retriever().invoke(question)

    if not docs:
        return {"messages": [AIMessage(content=FALLBACK)], "retrieved": []}

    # Answer only from the numbered sources
    system = SystemMessage(content=PROMPT.format(context=format_context(docs)))

    # Invoke model
    answer = get_chat_model("answer").invoke([system, HumanMessage(content=question)])

    # Final parsed output with sources + disclaimer
    final = f"{answer.content}\n\n**Sources**\n{format_sources(docs)}\n\n{DISCLAIMER}"
    return {"messages": [AIMessage(content=final)], "retrieved": docs}
