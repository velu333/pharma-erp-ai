import re
import shutil
from pathlib import Path
import pickle
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from bm25_index import BM25Retriever
from langchain_core.documents import Document


BASE_DIR = Path(__file__).resolve().parent.parent

VECTOR_DB = BASE_DIR / "vector_db"

IMPLEMENTATION_EXAMPLES = Path("implementation_examples")

TRYTON_SOURCE = (
    BASE_DIR
    / "source"
    / "tryton"
)

KNOWLEDGE = BASE_DIR / "knowledge"

CUSTOM_MODULES = Path(
    r"C:\projects\pharma-erp\custom_modules"
)


def save_pickle(
    data,
    file_name,
):
    """
    Save Python object as pickle file.
    """

    with open(
        file_name,
        "wb",
    ) as f:

        pickle.dump(
            data,
            f
        )

# --------------------------------------------------
# Load documents
# --------------------------------------------------

def load_folder(folder, source_category):

    documents = []

    if not folder.exists():
        print(f"Skipping {folder}")
        return documents

    for file in folder.rglob("*"):

        if file.suffix.lower() not in (
            ".md",
            ".py",
            ".xml",
            ".cfg",
        ):
            continue

        print(f"Loading: {file}")

        loader = TextLoader(
            str(file),
            encoding="utf-8",
        )

        docs = loader.load()            
       
        
       
        for doc in docs:

            try:
                module = (
                    file.relative_to(folder)
                    .parts[0]
                )

            except Exception:
                module = "general"

            doc.metadata.update(
                {
                    "file_name": file.name,
                    "source_category": source_category,
                    "module": module,
                    "source": str(file),
                    "extension": file.suffix,
                    "path": str(file.parent),

                    # ---------------------------------
                    # Tryton view metadata
                    # ---------------------------------
                    "is_view_file": (
                        file.suffix.lower() == ".xml"
                        and file.parent.name.lower() == "view"
                    ),

                    "view_type": (
                        "form"
                        if (
                            file.suffix.lower() == ".xml"
                            and "form" in file.name.lower()
                        )
                        else "tree"
                        if (
                            file.suffix.lower() == ".xml"
                            and "tree" in file.name.lower()
                        )
                        else ""
                    ),
                }
            )

            documents.append(doc)

    return documents

# --------------------------------------------------
# Metadata extraction
# --------------------------------------------------

def extract_tryton_model_name(content):

    match = re.search(
        r'__name__\s*=\s*[\'"]([^\'"]+)[\'"]',
        content,
    )

    if match:
        return match.group(1)

    return None



def extract_class_name(content):

    match = re.search(
        r"class\s+(\w+)",
        content,
    )

    if match:
        return match.group(1)

    return None



def extract_base_classes(content):

    match = re.search(
        r"class\s+\w+\((.*?)\):",
        content,
        re.DOTALL,
    )


    if not match:
        return []


    return [
        b.strip()
        for b in match.group(1).split(",")
    ]



def extract_method_names(content):
    """
    Extract method names from a Python class.

    Used for Tryton semantic indexing.
    """

    methods = re.findall(
        r"^\s*def\s+(\w+)",
        content,
        flags=re.MULTILINE,
    )

    return methods

def extract_business_methods(methods):
    """
    Select methods that describe business operations.
    """

    ignored_prefixes = (
        "_",
        "default_",
        "on_change_with",
        "validate",
        "search",
    )

    business_methods = []

    for method in methods:

        if method.startswith(ignored_prefixes):
            continue

        business_methods.append(method)

    return business_methods


# --------------------------------------------------
# Split Python by class
# --------------------------------------------------

def split_python_document(doc):

    content = doc.page_content
    
    
    print("FILE:", doc.metadata.get("source"))
    print("CONTENT LENGTH:", len(content))
    print("CONTAINS CLASS SALE:", "class Sale" in content)

   
        

    parts = re.split(
        r"(?=^class\s+\w+)",
        content,
        flags=re.MULTILINE,
    )

    print("Printing regex content in split python document function started\n")
    print("NUMBER OF PARTS:", len(parts))

    for part in parts:
        part = part.strip()
        if not part.startswith("class "):
            continue
        class_name = extract_class_name(part)
        if class_name == "Sale":        
            print("=" * 80)
            print("FOUND EXACT CLASS SALE")
            print("=" * 80)
            print("Class Name:", class_name)
            print(part[:500])

    print("Printing regex content in split python document function ended\n")

    chunks = []

    for part in parts:

        part = part.strip()

        if not part.startswith("class "):
            continue

        new_doc = doc.model_copy(
            deep=True
        )

        new_doc.page_content = part

        # --------------------------------------------------
        # Basic metadata
        # --------------------------------------------------

        new_doc.metadata["class_length"] = (
            len(part)
        )

        new_doc.metadata["line_count"] = (
            len(part.splitlines())
        )

        new_doc.metadata["module_file"] = (
            Path(
                doc.metadata["file_name"]
            ).stem
        )

        new_doc.metadata["folder"] = (
            Path(
                doc.metadata["path"]
            ).name
        )

        # --------------------------------------------------
        # Extract class name
        # --------------------------------------------------

        class_name = extract_class_name(
            part
        )

        if class_name:

            new_doc.metadata[
                "class_name"
            ] = class_name

        # --------------------------------------------------
        # Extract Tryton model
        # --------------------------------------------------
        # Debug code
        if class_name == "SaleReport":
            print("=" * 80)
            print("SALEREPORT CONTENT BEFORE MODEL EXTRACTION")
            print("=" * 80)
            print(part)
            print("=" * 80)
            print("SALEREPORT CONTENT BEFORE MODEL EXTRACTION ended")


        model_name = (
            extract_tryton_model_name(
                part
            )
        )

        if class_name == "Sale":
            print("=" * 80)
            print("SALE MODEL EXTRACTION")
            print("=" * 80)
            print("Class Name:", class_name)
            print("Extracted Model:", model_name)

        if model_name:

            new_doc.metadata[
                "tryton_model"
            ] = model_name

        # --------------------------------------------------
        # Debug class detection
        # --------------------------------------------------

        print("\n" + "=" * 80)
        print("CLASS DETECTION DEBUG")
        print("=" * 80)

        print(
            "Class:",
            class_name
        )

        print(
            "Model:",
            model_name
        )

        # --------------------------------------------------
        # Determine business model
        # --------------------------------------------------

        if (
            model_name
            and "." in model_name
            and not model_name.startswith(
                "ir."
            )
            and not model_name.startswith(
                "res."
            )
        ):

            new_doc.metadata[
                "is_business_model"
            ] = True

        else:

            new_doc.metadata[
                "is_business_model"
            ] = False

        # --------------------------------------------------
        # Extract base classes
        # --------------------------------------------------

        base_classes = (
            extract_base_classes(
                part
            )
        )

        print(
            "Base Classes:",
            base_classes
        )

        if base_classes:

            new_doc.metadata[
                "base_classes"
            ] = ",".join(
                base_classes
            )

        # --------------------------------------------------
        # Extract business methods
        # --------------------------------------------------

        methods = extract_method_names(
            part
        )

        business_methods = (
            extract_business_methods(
                methods
            )
        )

        if business_methods:

            new_doc.metadata[
                "methods"
            ] = ",".join(
                business_methods
            )

        # --------------------------------------------------
        # Classify Tryton object
        # --------------------------------------------------

        bases = ",".join(
            base_classes
        )

        if "PoolMeta" in bases:

            new_doc.metadata[
                "python_type"
            ] = (
                "tryton_model_extension"
            )

        elif "Report" in bases:

            new_doc.metadata[
                "python_type"
            ] = (
                "tryton_report"
            )

        elif (
            "Wizard" in bases
            or "StateView" in bases
            or "StateTransition" in bases
        ):

            new_doc.metadata[
                "python_type"
            ] = (
                "tryton_wizard"
            )

        elif (
            "ModelSQL" in bases
            or "ModelView" in bases
        ):

            new_doc.metadata[
                "python_type"
            ] = (
                "tryton_model_definition"
            )

        else:

            new_doc.metadata[
                "python_type"
            ] = (
                "python_class"
            )


        # Determine business level ( header or item)

        if model_name in (
            "sale.sale",
            "purchase.purchase",
        ):
            new_doc.metadata["business_level"] = "header"

        elif model_name in (
            "sale.line",
            "purchase.line",
        ):
            new_doc.metadata["business_level"] = "line"

        elif new_doc.metadata.get("python_type") == "tryton_report":
            new_doc.metadata["business_level"] = "report"

        else:
            new_doc.metadata["business_level"] = "unknown"

        # --------------------------------------------------
        # Determine document type
        # --------------------------------------------------

        print("printing debug info related to sale python type started")
        if class_name == "Sale":
                print("=" * 80)
                print("SALE PYTHON TYPE")
                print("=" * 80)
                print("Base Classes:", base_classes)
                print("Python Type:", new_doc.metadata.get("python_type"))
        print("printing debug info related to sale python type ended")

        if (
            model_name in (
                "sale.sale",
                "purchase.purchase",
                "party.party",
                "product.product",
            )
            and new_doc.metadata.get("python_type")
            == "tryton_model_definition"
        ):
            new_doc.metadata["document_type"] = ("complete_class")
            

        else:
            new_doc.metadata["document_type"] = "class"

     
       
        # --------------------------------------------------
        # Add class chunk
        # --------------------------------------------------

        chunks.append(
            new_doc
        )

    return chunks

def create_class_summary(doc):
    """
    Create a semantic summary of a Tryton class.

    This summary is intended for embedding into the vector database,
    so it focuses on what the class represents rather than its code.
    """

    MODEL_DESCRIPTIONS = {
        "sale.sale":
            "Represents customer sales orders. "
            "Handles quotations, confirmations, invoicing, shipment creation "
            "and completion of the sales workflow.",

        "sale.line":
            "Represents individual line items within a sales order.",

        "purchase.purchase":
            "Represents supplier purchase orders and the purchasing workflow.",

        "purchase.line":
            "Represents individual purchase order lines.",

        "stock.move":
            "Represents inventory movements between stock locations.",

        "party.party":
            "Represents customers, suppliers and other business partners.",

        "product.product":
            "Represents sellable or purchasable products.",

        "account.invoice":
            "Represents customer and supplier invoices.",
    }

    metadata = doc.metadata.copy()

    class_name = metadata.get(
        "class_name",
        "Unknown"
    )

    module = metadata.get(
        "module",
        "Unknown"
    )

    model_name = metadata.get(
        "tryton_model",
        "Unknown"
    )

    python_type = metadata.get(
        "python_type",
        ""
    )

    base_classes = metadata.get(
        "base_classes",
        ""
    )

    methods = metadata.get(
        "methods",
        ""
    )

    file_name = metadata.get(
        "file_name",
        ""
    )

    line_count = metadata.get(
        "line_count",
        0
    )

    business_description = MODEL_DESCRIPTIONS.get(
        model_name,
        "Represents a business object within the Tryton ERP framework."
    )

    method_list = methods.split(",")

    methods_summary = ", ".join(
        method.strip()
        for method in method_list[:10]
        if method.strip()
    )

    if len(method_list) > 10:
        methods_summary += ", ..."

    summary = f"""
The class '{class_name}' belongs to the Tryton '{module}' module.

It defines the business model '{model_name}'.

{business_description}

This class is implemented as a {python_type} and inherits from
{base_classes}.

The implementation is contained in the file '{file_name}' and
contains approximately {line_count} lines of source code.

Important business operations implemented by this class include:
{methods_summary}.

This class participates in the business logic of the '{module}'
module and may be extended by custom Tryton modules using PoolMeta
when additional fields or business rules are required.
"""

    metadata["document_type"] = "class_summary"

    summary_doc = Document(
        page_content=summary,
        metadata=metadata,
    )

    return summary_doc



# --------------------------------------------------
# Main ingestion
# --------------------------------------------------

def main():

    # --------------------------------------------------
    # Load documents
    # --------------------------------------------------

    documents = []

    documents.extend(
        load_folder(
            IMPLEMENTATION_EXAMPLES,
            "implementation_story",
        )
    )

    documents.extend(
        load_folder(
            TRYTON_SOURCE,
            "tryton_source",
        )
    )

    

    documents.extend(
        load_folder(
            KNOWLEDGE,
            "knowledge",
        )
    )

    documents.extend(
        load_folder(
            CUSTOM_MODULES,
            "custom_module",
        )
    )

    
    # Save the unprocessed documents of tryton_source to a pickle file
        
    save_pickle(
        documents,
        "raw_documents.pkl"
    )

    print(
        f"\nLoaded {len(documents)} documents"
    )


    # --------------------------------------------------
    # Text splitter
    # --------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )


    # --------------------------------------------------
    # Create chunks
    # --------------------------------------------------

    chunks = []

    for doc in documents:

        # --------------------------------------------------
        # Implementation stories
        # --------------------------------------------------

        if (
            doc.metadata.get("type")
            == "implementation_story"
        ):

            chunks.append(doc)


        # --------------------------------------------------
        # Python source files
        # --------------------------------------------------

        elif (
            doc.metadata.get("extension")
            == ".py"
        ):

            python_chunks = (
                split_python_document(doc)
            )
           
            for py_doc in python_chunks:
                document_type = py_doc.metadata.get(
                    "document_type"
                )

                
                # Complete business models
                if document_type == "complete_class":                    
                    # Store the complete class
                    chunks.append(py_doc)
                    

                    # Store semantic summary
                    chunks.append(
                        create_class_summary(py_doc)
                    )                    

                else:                 

                    split_docs = (
                        splitter.split_documents(
                            [py_doc]
                        )
                    )


                    # --------------------------------------------------
                    # Preserve class metadata
                    # --------------------------------------------------

                    for chunk in split_docs:

                        chunk.metadata.update(
                            py_doc.metadata
                        )

                        chunk.metadata[
                            "document_type"
                        ] = "code_chunk"


                    # --------------------------------------------------
                    # Add code chunks
                    # --------------------------------------------------

                    chunks.extend(split_docs)


        # --------------------------------------------------
        # Other documents
        # XML, knowledge, custom module files, etc.
        # --------------------------------------------------

        else:

            split_docs = (
                splitter.split_documents(
                    [doc]
                )
            )

            chunks.extend(split_docs)


    # Debug code
    for chunk in chunks:
        if (
            chunk.metadata.get("class_name") == "Sale"
            and chunk.metadata.get("tryton_model") == "sale.sale"
        ):    
            print("=" * 80)
            print("SALE FOUND IMMEDIATELY BEFORE CREATED CHUNKS")
            print("=" * 80)
            print("Class:", chunk.metadata.get("class_name"))
            print("Model:", chunk.metadata.get("tryton_model"))
            print(
                "Document Type:",
                chunk.metadata.get("document_type"),
            )
    print(
        f"Created {len(chunks)} chunks"
    )


    # --------------------------------------------------
    # Count chunk types
    # --------------------------------------------------

    python_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("extension")
        == ".py"
    )

    model_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("python_type")
        == "tryton_model_definition"
    )

    extension_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("python_type")
        == "tryton_model_extension"
    )

    wizard_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("python_type")
        == "tryton_wizard"
    )

    report_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("python_type")
        == "tryton_report"
    )

    summary_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("document_type")
        == "class_summary"
    )

    code_chunks = sum(
        1
        for c in chunks
        if c.metadata.get("document_type")
        == "code_chunk"
    )

    # Debug code
    for chunk in chunks:
        if (
            chunk.metadata.get("class_name") == "Sale"
            and chunk.metadata.get("tryton_model") == "sale.sale"
        ):
            print("=" * 80)
            print("SALE FOUND AFTER COUNTING")
            print("=" * 80)
            print("Class:", chunk.metadata.get("class_name"))
            print("Model:", chunk.metadata.get("tryton_model"))
            print(
                "Document Type:",
                chunk.metadata.get("document_type"),
            )
                


    print(
        f"Python chunks : {python_chunks}"
    )

    print(
        f"Model chunks  : {model_chunks}"
    )

    print(
        f"Extensions    : {extension_chunks}"
    )

    print(
        f"Wizards       : {wizard_chunks}"
    )

    print(
        f"Reports       : {report_chunks}"
    )

    print(
        f"Class summaries : {summary_chunks}"
    )

    print(
        f"Code chunks     : {code_chunks}"
    )


    # --------------------------------------------------
    # Check for duplicate chunks
    # --------------------------------------------------

    print(
        "\nChecking for duplicate chunks..."
    )

    print(
        "Total chunks:",
        len(chunks)
    )

    unique_chunks = len(
        set(
            (
                chunk.metadata.get("source"),
                chunk.page_content,
            )
            for chunk in chunks
        )
    )

    print(
        "Unique source+content:",
        unique_chunks
    )

    # Debug code
    for chunk in chunks:
        if (
            chunk.metadata.get("class_name") == "Sale"
            and chunk.metadata.get("tryton_model") == "sale.sale"
        ):
            print("=" * 80)
            print("SALE FOUND AFTER DUPLICATE CHECK")
            print("=" * 80)
            print("Class:", chunk.metadata.get("class_name"))
            print("Model:", chunk.metadata.get("tryton_model"))
            print(
                "Document Type:",
                chunk.metadata.get("document_type"),
            )
            


    # Save the processed documents to a pickle file
    save_pickle(
        chunks,
        "processed_documents.pkl",
    )


    # --------------------------------------------------
    # Build BM25 index
    # --------------------------------------------------

    print(
        "\nBuilding BM25 index..."
    )

    bm25 = BM25Retriever()

    bm25.build(chunks)

    print(
        f"BM25 indexed {len(chunks)} chunks"
    )

    bm25.save(
        "bm25.pkl"
    )

    print(
        "BM25 index saved to bm25.pkl"
    )


    # --------------------------------------------------
    # Create embeddings
    # --------------------------------------------------

    print(
        "\nCreating embeddings..."
    )

    embeddings = HuggingFaceEmbeddings(
        model_name=(
            "sentence-transformers/"
            "all-MiniLM-L6-v2"
        )
    )


    # --------------------------------------------------
    # Remove existing vector database
    # --------------------------------------------------

    if VECTOR_DB.exists():

        print(
            "Removing existing vector database..."
        )

        shutil.rmtree(
            VECTOR_DB
        )


    # --------------------------------------------------
    # Validate metadata
    # --------------------------------------------------

    print(
        "\nValidating metadata..."
    )

    for chunk in chunks:

        for key, value in (
            chunk.metadata.items()
        ):

            if isinstance(
                value,
                list,
            ):

                print(
                    "\nList metadata found"
                )

                print(
                    "Key:",
                    key,
                )

                print(
                    "Value:",
                    value,
                )

                print(
                    "File:",
                    chunk.metadata.get(
                        "source"
                    ),
                )

                raise Exception(
                    "List metadata is not allowed"
                )


    # --------------------------------------------------
    # Print sample metadata
    # --------------------------------------------------

    print(
        "\nSample metadata:"
    )

    print(
        chunks[0].metadata
    )


    # --------------------------------------------------
    # Check complete class documents
    # ------------------------------------------------
    print("\n")
    print("=" * 80)
    print("CHECK COMPLETE CLASS DOCUMENTS")
    print("=" * 80)

    complete_class_count = 0
    for doc in chunks:

        if (
            doc.metadata.get("tryton_model")
            == "sale.sale"
        ):

            print(
                "Source:",
                doc.metadata.get("source")
            )

            print(
                "Class:",
                doc.metadata.get("class_name")
            )

            print(
                "Model:",
                doc.metadata.get("tryton_model")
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
                "Length:",
                doc.metadata.get("class_length")
            )

            print("-" * 80)

        if (
            doc.metadata.get("document_type")
            == "complete_class"
        ):

            complete_class_count += 1


    print(
        "Total sale.sale documents:",
        complete_class_count
    )


    # --------------------------------------------------
    # Create Chroma vector database
    # --------------------------------------------------

    print(
        "\nCreating Chroma vector database..."
    )

    db = Chroma.from_documents(
        chunks,
        embeddings,
        persist_directory=str(
            VECTOR_DB
        ),
    )


    # --------------------------------------------------
    # Test Chroma retrieval
    # --------------------------------------------------
    test_query = "purchase.purchase"
    docs = db.similarity_search(
        test_query,
        k=10,
    )

    print(
        "\nTesting Chroma..."
    )

    for d in docs:

        print(
            "Document Type:",
            d.metadata.get(
                "document_type"
            ),
        )

        print(
            "Tryton Model:",
            d.metadata.get(
                "tryton_model"
            ),
        )

        print(
            "Source:",
            d.metadata.get(
                "source"
            ),
        )

        print()


    # --------------------------------------------------
    # Print collection count
    # --------------------------------------------------

    print(
        "Collection count:",
        db._collection.count()
    )


    print(
        "\nVectorization completed successfully."
    )


    # --------------------------------------------------
    # Test XML metadata
    # --------------------------------------------------

    for chunk in chunks:

        if (
            chunk.metadata.get(
                "file_name"
            )
            == "sale_form.xml"
        ):

            print(
                "\nSample sale_form.xml metadata:"
            )

            print(
                chunk.metadata
            )

            break
   



if __name__ == "__main__":
    main()