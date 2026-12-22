import sys
from bm25_index import BM25Retriever
from intent.analyzer import IntentAnalyzer
from llm import get_llm

# --------------------------------------------------

# Configure UTF-8 output

# --------------------------------------------------

sys.stdout.reconfigure(
encoding="utf-8"
)

# --------------------------------------------------

# Load BM25 index

# --------------------------------------------------

bm25 = BM25Retriever.load(
"bm25.pkl"
)

bm25.debug_sale_documents()
# --------------------------------------------------

# Create LLM

# --------------------------------------------------

llm = get_llm()

# --------------------------------------------------

# Create Intent Analyzer

# --------------------------------------------------

analyzer = IntentAnalyzer(
llm
)

# --------------------------------------------------

# User query

# --------------------------------------------------

query = (
"Add customer_order_ref field "
"to Sale model"
)

# --------------------------------------------------

# Analyze intent

# --------------------------------------------------

intent = analyzer.analyze(
query
)

print(
"\n" + "=" * 80
)

print(
"INTENT"
)

print(
"=" * 80
)

print(
intent
)

# --------------------------------------------------

# Debug:

# Show all indexed sale documents

# --------------------------------------------------

print(
"\n" + "=" * 80
)

print(
"INDEXED SALE DOCUMENTS"
)

print(
"=" * 80
)

for doc in bm25.documents:


    if (
        doc.metadata.get("module")
        == intent.get("module")
    ):

        print(
            doc.metadata.get("source"),
            "| type:",
            doc.metadata.get("type"),
            "| document_type:",
            doc.metadata.get(
                "document_type"
            ),
            "| python_type:",
            doc.metadata.get(
                "python_type"
            ),
            "| model:",
            doc.metadata.get(
                "tryton_model"
            ),
            "| class:",
            doc.metadata.get(
                "class_name"
            ),
        )



# Debug code

print("=" * 80)
print("SALE METADATA EXACT CHECK")
print("=" * 80)

for doc in bm25.documents:
    if doc.metadata.get("class_name") == "Sale":
        print("class_name value:", repr(doc.metadata.get("class_name")))
        print("tryton_model value:", repr(doc.metadata.get("tryton_model")))
        print("class_name type:", type(doc.metadata.get("class_name")))
        print("tryton_model type:", type(doc.metadata.get("tryton_model")))

count = 0

for doc in bm25.documents:

    if (
        doc.metadata.get("tryton_model")
        == "sale.sale"
    ):
        # Debug code
        print("FOUND SALE.SALE DOCUMENT")
        print(
            "Source:",
            doc.metadata.get("source")
        )

        print(
            "Type:",
            doc.metadata.get("type")
        )

        print(
            "Document Type:",
            doc.metadata.get("document_type")
        )

        print(
            "Python Type:",
            doc.metadata.get("python_type")
        )

        print(
            "Model:",
            doc.metadata.get("tryton_model")
        )

        print(
            "Class:",
            doc.metadata.get("class_name")
        )

        print(
            "Content Length:",
            len(doc.page_content)
        )

        print("-" * 80)

        count += 1

print(
    "Total sale.sale documents:",
    count
)





# --------------------------------------------------

# Two-stage retrieval

# --------------------------------------------------

stage1_results, stage2_results = (
bm25.retrieve_for_intent(
intent,
k=5,
)
)

# ==================================================

# STAGE 1 RESULTS

# ==================================================

print(
"\n" + "=" * 80
)

print(
"STAGE 1 RESULTS"
)

print(
"=" * 80
)

print(
"Number of results:",
len(stage1_results)
)

for i, (doc, score) in enumerate(
stage1_results,
1,
):


    print(
        "\n" + "-" * 80
    )

    print(
        "Stage 1 Result",
        i
    )

    print(
        "Score:",
        score
    )

    print(
        "Source:",
        doc.metadata.get(
            "source"
        )
    )

    print(
        "Type:",
        doc.metadata.get(
            "type"
        )
    )

    print(
        "Document Type:",
        doc.metadata.get(
            "document_type"
        )
    )

    print(
        "Python Type:",
        doc.metadata.get(
            "python_type"
        )
    )

    print(
        "Model:",
        doc.metadata.get(
            "tryton_model"
        )
    )

    print(
        "Class:",
        doc.metadata.get(
            "class_name"
        )
    )

    print(
        "Base Classes:",
        doc.metadata.get(
            "base_classes"
        )
    )

    print(
        "\nContent:"
    )

    print(
        doc.page_content
    )


# ==================================================

# STAGE 2 RESULTS

# ==================================================

print(
"\n" + "=" * 80
)

print(
"STAGE 2 RESULTS"
)

print(
"=" * 80
)

print(
"Number of results:",
len(stage2_results)
)

for i, (doc, score) in enumerate(
stage2_results,
1,
):


    print(
        "\n" + "-" * 80
    )

    print(
        "Stage 2 Result",
        i
    )

    print(
        "Score:",
        score
    )

    print(
        "Source:",
        doc.metadata.get(
            "source"
        )
    )

    print(
        "Type:",
        doc.metadata.get(
            "type"
        )
    )

    print(
        "Document Type:",
        doc.metadata.get(
            "document_type"
        )
    )

    print(
        "Python Type:",
        doc.metadata.get(
            "python_type"
        )
    )

    print(
        "Model:",
        doc.metadata.get(
            "tryton_model"
        )
    )

    print(
        "Class:",
        doc.metadata.get(
            "class_name"
        )
    )

    print(
        "Base Classes:",
        doc.metadata.get(
            "base_classes"
        )
    )

    print(
        "\nContent:"
    )

    print(
        doc.page_content
    )


# Build LLM context
context_parts = []
for doc, score in stage1_results:
    context_parts.append(
        "SOURCE TYPE: STAGE 1\n"
        "DOCUMENT TYPE: "
        + str(doc.metadata.get("type"))
        + "\n"
        "SOURCE: "
        + str(doc.metadata.get("source"))
        + "\n\n"
        + doc.page_content
    )

for doc, score in stage2_results:
    context_parts.append(
        "SOURCE TYPE: STAGE 2\n"
        "DOCUMENT TYPE: "
        + str(doc.metadata.get("document_type"))
        + "\n"
        "PYTHON TYPE: "
        + str(doc.metadata.get("python_type"))
        + "\n"
        "TRYTON MODEL: "
        + str(doc.metadata.get("tryton_model"))
        + "\n"
        "CLASS: "
        + str(doc.metadata.get("class_name"))
        + "\n"
        "SOURCE: "
        + str(doc.metadata.get("source"))
        + "\n\n"
        + doc.page_content
    )

context = "\n\n" + ("\n\n" + "=" * 80 + "\n\n").join(
    context_parts
)

print(
    "\n" + "=" * 80
)

print(
    "FINAL LLM CONTEXT"
)

print(
    "=" * 80
)

print(
    context
)

print(
    "FINAL LLM CONTEXT ended"
)

# Build final implementation prompt

# --------------------------------------------------
# Build final implementation prompt
# --------------------------------------------------

final_prompt = (
    "You are an expert Tryton developer.\n\n"
    "USER REQUEST:\n"
    + query
    + "\n\n"
    "INTENT:\n"
    + str(intent)
    + "\n\n"
    "RETRIEVED CONTEXT:\n"
    + context
    + "\n\n"
    "TASK:\n"
    "Using the retrieved context, provide the correct Tryton "
    "implementation for the user's request.\n"
    "Use the existing Sale model structure as the reference.\n"
    "Do not invent unrelated changes.\n"
    "Explain which files need to be changed and provide the "
    "complete code changes required."
)

print(
    "\n" + "=" * 80
)

print(
    "FINAL IMPLEMENTATION PROMPT"
)

print(
    "=" * 80
)

print(" final prompt sent to llm started")

print(
    final_prompt
)
print(" final prompt sent to llm ended")


# Generate implementation

response = llm.invoke(
    final_prompt
)

print(
    "\n" + "=" * 80
)

print(
    "LLM IMPLEMENTATION"
)

print(
    "=" * 80
)
print("Final LLM response started")
print(
    response.content
)
print("Final LLM response ended")