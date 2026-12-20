from datetime import date
from pathlib import Path

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt

from carecompass.agent.tools.care import (
    book_appointment,
    cancel_appointment,
    find_provider,
    list_slots,
)
from carecompass.llm import get_chat_model

PROMPT = (Path(__file__).parent.parent / "prompts" / "care_navigator.md").read_text()


@dynamic_prompt
def prompt_with_today(request: ModelRequest) -> str:
    # Built on every call, so "tomorrow" or "next Tuesday" is always relative to the real date

    return PROMPT.format(today=date.today().isoformat())


def build_care_navigator(checkpointer=None):  # type: ignore[no-untyped-def]
    return create_agent(
        model=get_chat_model("answer"),
        tools=[find_provider, list_slots, book_appointment, cancel_appointment],
        middleware=[prompt_with_today],
        checkpointer=checkpointer,
    )
