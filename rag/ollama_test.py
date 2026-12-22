import ollama


response = ollama.chat(
    model="qwen2.5-coder:1.5b",
    messages=[
        {
            "role": "user",
            "content": """
            Explain how to extend a Tryton model
            using PoolMeta.
            """
        }
    ],
)


print(response["message"]["content"])