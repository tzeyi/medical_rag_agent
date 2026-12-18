from pathlib import Path
from typing import Any

from langchain.messages import SystemMessage
from pydantic import BaseModel, Field

from carecompass.agent.state import AgentState, Route
from carecompass.llm import get_chat_model

ROUTER_PROMPT = (Path(__file__).parent / " prompts" / "router.md").read_text()


class RouteDecision(BaseModel):
    route: Route = Field(
        description="Which specialist should handle the latest user message"
    )  # LLM reads this description
    reason: str = Field(description="One short sentence explaining the choice")


def route_node(state: AgentState) -> dict[str, Any]:
    llm = get_chat_model("fast").with_structured_output(RouteDecision)
    decision = llm.invoke([SystemMessage(ROUTER_PROMPT), *state["messages"][-6:]])

    # Needed to pass mypy check, as with_structured_output returns dict | BaseModel
    assert isinstance(decision, RouteDecision)
    return {"route": decision.route}
