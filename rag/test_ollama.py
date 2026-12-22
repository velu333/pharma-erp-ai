from langchain_ollama import OllamaLLM

llm = OllamaLLM(
    model="qwen2.5-coder:1.5b"
)

response = llm.invoke(
    "Explain why Tryton uses PoolMeta in one paragraph."
)

print(response)