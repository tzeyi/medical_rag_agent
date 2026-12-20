from langgraph.checkpoint.memory import InMemorySaver

from carecompass.agent.nodes.care_navigator import build_care_navigator

agent = build_care_navigator(checkpointer=InMemorySaver())  # interrupts need a checkpointer
config = {"configurable": {"thread_id": "test-1"}}

out = agent.invoke(
    {
        "messages": [
            ("user", "Book me a dermatologist in Springfield tomorrow at 11am. My name is Alex.")
        ]
    },
    config,
)
print(out.get("__interrupt__"))  # the confirmation request

# out = agent.invoke(Command(resume=True), config)  # the patient says "yes"
# print(out["messages"][-1].content)              # "Booked: appointment #..."
