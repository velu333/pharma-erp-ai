from pathlib import Path

from retriever import retrieve_documents


BASE_DIR = Path(__file__).resolve().parent.parent


query = """
Implement the Tryton Sale extension
to add customer_reference.
"""

results = retrieve_documents(query)

prompt = """
You are a senior Tryton ERP developer.

Use ONLY the supplied context.

Generate production-quality Tryton code.
"""

for doc in results:

    prompt += "\n\n"
    prompt += "=" * 80
    prompt += "\n"

    prompt += doc.metadata["source"]

    prompt += "\n\n"

    prompt += doc.page_content

print(prompt)