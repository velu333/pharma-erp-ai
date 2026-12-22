import io
import sys
import requests

from retriever import retrieve_documents


MODEL = "qwen2.5-coder:1.5b"


query = """
Implement a Tryton extension module.

Extend sale.sale using PoolMeta.

Add a Char field called customer_reference.

Show the field on the Sale form.

Generate all required files.
"""


results = retrieve_documents(query)


prompt = """
You are a senior Tryton ERP developer.

You are generating production-quality Tryton 7.6 code.

Use ONLY the supplied context.

Return:

1. Folder structure

2. tryton.cfg

3. __init__.py

4. sale.py

5. sale.xml

6. sale_form.xml

7. Explain why each file is needed.

"""


for doc in results:

    prompt += "\n\n"
    prompt += "=" * 80
    prompt += "\n"

    prompt += doc.metadata["source"]

    prompt += "\n\n"

    prompt += doc.page_content


response = requests.post(

    "http://localhost:11434/api/generate",

    json={

        "model": MODEL,

        "prompt": prompt,

        "stream": False

    }

)

print(response.json()["response"])

result = response.json()["response"]

with open(
    "generated_code.md",
    "w",
    encoding="utf-8"
) as f:
    f.write(result)

print("Generated code saved to generated_code.md")