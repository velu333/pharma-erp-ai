from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
import re


BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB = BASE_DIR / "vector_db"
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

_db = Chroma(
    persist_directory=str(VECTOR_DB),
    embedding_function=embeddings,
)

print(
    "Chroma collection count:",
    _db._collection.count()
)


def detect_query_intent(query):
    """
    Detect Tryton query requirements.
    """

    query = query.lower()

    intent = {
        "exclude_reports": False,
        "exclude_extensions": False,
        "need_model_definition": False,
    }


    if (
        "not reports" in query
        or "original model" in query
    ):
        intent["exclude_reports"] = True


    if (
        "not extensions" in query
        or "original model" in query
    ):
        intent["exclude_extensions"] = True


    if (
        "modelsql" in query
        or "model definition" in query
    ):
        intent["need_model_definition"] = True


    return intent


def extract_tryton_model(query):
    """
    Extract a Tryton model from the user's query.

    Examples
    --------
    sale.sale
    purchase.purchase
    account.invoice
    party.party
    """

    match = re.search(
        r"\b[a-z_]+\.[a-z_]+\b",
        query,
        flags=re.IGNORECASE,
    )

    if match:
        return match.group(0).lower()

    return None


def score_document(doc, query):
    """
    Rank retrieved documents based on Tryton relevance.
    """

    score = 0

    metadata = doc.metadata

    query = query.lower()

    file_name = metadata.get(
        "file_name",
        ""
    ).lower()

    doc_type = metadata.get(
        "type",
        ""
    )

    python_type = metadata.get(
        "python_type",
        ""
    )

    tryton_model = metadata.get(
        "tryton_model",
        ""
    )

    source = metadata.get(
        "source",
        ""
    ).lower()

    document_type = metadata.get(
        "document_type",
        ""
    )


    # --------------------------------
    # Implementation requirement docs
    # --------------------------------

    if doc_type == "implementation_story":
        score += 250


    # --------------------------------
    # Custom modules
    # --------------------------------

    if doc_type == "custom_module":
        score += 80


    # --------------------------------
    # Exact model requested
    # --------------------------------

    if tryton_model and tryton_model.lower() in query:
        score += 120


    # --------------------------------
    # Main business models
    # --------------------------------
    if tryton_model:
        if tryton_model == "sale.sale":
            if python_type == "tryton_model_definition":
                score += 80
            elif python_type == "tryton_model_extension":
                score += 60
        elif python_type == "tryton_model_extension":
            score += 10
   

    # Exact business object preference
    if "sale.sale" in query:
        if tryton_model == "sale.sale":
            score += 80
        elif tryton_model.startswith("stock."):
            score -= 50
       

    # --------------------------------
    # Class summaries
    # --------------------------------

    if document_type == "class_summary":
        score += 40


    # --------------------------------
    # Model definitions
    # --------------------------------

    if (
        python_type == "tryton_model_definition"
        and metadata.get("extension") == ".py"
    ):
        score += 20


    # --------------------------------
    # Penalize reports
    # --------------------------------

    if "report" in file_name:
        score -= 50


    if "reporting" in source:
        score -= 50


    if "reporting" in tryton_model:
        score -= 80

    if python_type == "tryton_report":
        score -= 100

    # --------------------------------
    # Penalize configuration/helper
    # --------------------------------

    if "configuration" in file_name:
        score -= 40


    # --------------------------------
    # Penalize technical models
    # --------------------------------

    if tryton_model.startswith(
        (
            "ir.",
            "res."
        )
    ):
        score -= 30


    # XML handling
    extension = metadata.get("extension")
    content = doc.page_content.lower()
    if extension == ".xml":
        # View metadata (NEW)
        if metadata.get("is_view_file"):
            score += 40
        
        if metadata.get("view_type") == "form":
            score += 20
        
        if file_name == "sale_form.xml":
            score += 120
        elif file_name == "sale_line_form.xml":
            score += 40
        elif file_name == "sale_tree.xml":
            score += 20

        elif metadata.get("view_type") == "tree":
            score += 20
        
        if "<field name=\"model\">sale.sale</field>" in content:
            score += 200

        elif "<field name=\"model\">sale.line</field>" in content:
            score += 80

        elif "<field name=\"model\">" in content:
            score -= 20

        # Tryton view definitions
        if "ir.ui.view" in content:

            # Exact business model view
            if "sale.sale" in content:
                score += 80
            else:
                score += 10
            
        # View inheritance examples are useful
        if "inherit" in content:
            score += 20
        
        # Field definitions in views
        if "<field name=" in content:
            score += 10

        # Custom view folder
        
                
        # View file naming convention
        file_name = metadata.get("file_name", "").lower()

       
        if "tree" in file_name:
            score += 20


         # Actions are less useful
        if "ir.action" in content:
            score -= 30
        
         # Messages are not coding examples
        if "ir.message" in content:
            score -= 50

    # Field requirement matching
    if doc_type == "implementation_story":

        if ("customer_reference" in content
        or "customer reference" in content
        ):

            score += 50

   

    # --------------------------------
    # Save score
    # --------------------------------

    metadata["retrieval_score"] = score

    return score


def retrieve_documents(query, k=5):
    """
    Retrieve Tryton relevant documents.
    """

    print("\nStarting retrieval")

    results = _db.max_marginal_relevance_search(
        query,
        k=100,
        fetch_k=300,
    )

    print("Number of Documents from Chroma:", len(results))

    print("\nDocuments returned by Chroma (before scoring) 1:\n")

    for doc in results:
        print(doc.metadata["file_name"])

    print("\nDocuments returned by Chroma (before scoring) 2:\n")
    

    for doc in results:
        print(
            doc.metadata.get("file_name"),
            "| view:",
            doc.metadata.get("is_view_file"),
            "| type:",
            doc.metadata.get("view_type"),
            "| path:",
            doc.metadata.get("path"),
        )

    intent = detect_query_intent(query)
    filtered = []
    for doc in results:
        python_type = doc.metadata.get(
        "python_type"
        )
    
        if (
            intent["exclude_reports"]
            and python_type == "tryton_report"
        ):
            continue

        if (
        intent["exclude_extensions"]
        and python_type == "tryton_model_extension"
        ):
            continue
        filtered.append(doc)
    results = filtered


    print(
        "Documents from Chroma:",
        len(results)
    )

    ranked = []

    for doc in results:

        score = score_document(
            doc,
            query,
        )

        ranked.append(
            (
                score,
                doc
            )
        )


    ranked.sort(
        key=lambda x: x[0],
        reverse=True,
    )


    unique = []

    seen = set()


    for score, doc in ranked:

        source = doc.metadata.get(
            "source"
        )


        if source in seen:
            continue


        seen.add(source)

        doc.metadata["retrieval_score"] = score

        unique.append(doc)


        if len(unique) >= k:
            break


    print(
        "Documents after ranking:",
        len(unique)
    )


    return unique