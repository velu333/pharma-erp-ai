from intent.analyzer import IntentAnalyzer
from langchain_ollama import ChatOllama
from intent.analyzer import IntentAnalyzer

# Create your LLM object here

llm = ChatOllama(
    model="gemma:2b-instruct",
    temperature=0
)

analyzer = IntentAnalyzer(llm)

query = "Add customer_order_ref field to Sale model"


intent = analyzer.analyze(query)

print("INTENT RESULT:")
print(intent)