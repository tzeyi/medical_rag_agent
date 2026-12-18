from typing import Literal

from langchain_core.documents import Document
from langgraph.graph import MessagesState

Route = Literal["health_info", "care_navigation", "escalate", "out_of_scope"]


class AgentState(MessagesState):
    """State of the agent, including conversation history and context."""

    route: Route | None
    retrieved: list[Document]  # Retrieved documents from the vector store
