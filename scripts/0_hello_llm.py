from carecompass.llm import get_chat_model

reply = get_chat_model(kind="answer").invoke(
    "Greet a patient of Fictional Northwind Hosptial in one sentence"
)

print(reply.content)
