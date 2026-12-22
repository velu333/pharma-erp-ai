import json
import re

def clean(text):
        return text.replace("*", "").strip()

import json


class IntentAnalyzer:

    def __init__(self, llm):
        self.llm = llm

    def analyze(self, user_query):

        prompt = f"""
You are a Tryton ERP expert.

Analyze the following development request.

User request:
{user_query}

IMPORTANT:
Return ONLY valid JSON.
Do not add explanations.
Do not use markdown.
Do not add ```json blocks.

Return exactly these fields:

{{
    "operation": "extend_model",
    "module": "sale",
    "model": "sale.sale",
    "new_field": "customer_order_ref",
    "field_type": "Char",
    "search_terms": [
        "PoolMeta",
        "sale.sale",
        "fields.Char"
    ]
}}
"""

        response = self.llm.invoke(prompt)

        content = response.content.strip()

        print("RAW CONTENT:")
        print(repr(content))

        # Remove markdown code fences if the model adds them
        content = content.replace("```json", "")
        content = content.replace("```", "")
        content = content.strip()

       
        try:
            intent = json.loads(content)
        
        except json.JSONDecodeError:
            print("LLM did not return valid JSON.")
            print("Raw response:")
            print(content)
            raise

        # Add retrieval artifact types
        if intent.get("operation") == "extend_model":
            intent["artifact_types"] = [
                "tryton_source",
                "custom_module",
                "implementation_story",
            ]

        return intent