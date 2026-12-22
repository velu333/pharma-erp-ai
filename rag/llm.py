from langchain_ollama import ChatOllama


def get_llm():
    return ChatOllama(
        # model="gemma:2b-instruct",
        model = "qwen2.5-coder:1.5b",
        temperature=0
    )