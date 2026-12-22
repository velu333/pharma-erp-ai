
from pathlib import Path
import pickle


BASE_DIR = Path(__file__).resolve().parent.parent.parent

PROCESSED_DOCUMENTS = (
    BASE_DIR / "processed_documents.pkl"
)


def load_documents():

    with open(
        PROCESSED_DOCUMENTS,
        "rb",
    ) as f:

        documents = pickle.load(f)

    return documents

def extract_target_name(user_query):
    """
    Extract target class name from user query.

    Example:
        Add customer_order_ref field to Sale model

    Returns:
        Sale
    """

    words = user_query.split()

    for index, word in enumerate(words):

        if word.lower() == "model":

            if index > 0:
                return words[index - 1]

    raise ValueError(
        "Could not identify target model"
    )

def resolve_target( target_name, documents,):
    """
    Resolve business target name to Tryton model metadata.

    Args:
        target_name:
            Business class name from user request.
            Example: "Sale"

        documents:
            List of LangChain Document objects
            generated during ingestion.

    Returns:
        Dictionary containing Tryton target information.
    """

    for doc in documents:

        metadata = doc.metadata

        if (
            metadata.get("class_name") == target_name
            and
            metadata.get("python_type")
            == "tryton_model_definition"
        ):

            return {
                "module": metadata.get("module"),
                "model": metadata.get("tryton_model"),
                "class": metadata.get("class_name"),
            }

    raise ValueError(
        f"Unable to resolve target: {target_name}"
    )


def extract_field_details(user_query):
    """
    Extract field information from user request.

    Example:
        Add customer_order_ref field to Sale model

    Returns:
        {
            "operation": "extend_model",
            "field": {
                "name": "customer_order_ref",
                "type": "Char"
            }
        }
    """

    words = user_query.split()

    field_name = None

    for index, word in enumerate(words):

        if word.lower() == "field" and index > 0:

            field_name = words[index - 1]
            break

    if not field_name:
        raise ValueError(
            "Field name not found"
        )

    return {
        "operation": "extend_model",
        "field": {
            "name": field_name,
            "type": "Char",
        },
    }



def build_implementation() -> dict:
    """
    Build the implementation section.

    Returns:
        dict: Implementation configuration.
    """

    return {
        "extension_module": "pharma_purchase_1",
        "use_poolmeta": True,
        "modify_standard_module": False,
    }


def build_ui(change):

    """
    Build the UI section.
    """

    field_name = change["field"]["name"]

    ui = {
        "extend_purchase_form": True,
        "display_field": field_name,
    }

    return ui


def build_artifacts(target):

    """
    Build the artifacts section.
    """

    module = target["module"]

    if module == "purchase":
        artifacts = [
            "tryton.cfg",
            "__init__.py",
            "purchase.py",
            "purchase.xml",
            "view/purchase_form.xml",
        ]

    elif module == "sale":
        artifacts = [
            "tryton.cfg",
            "__init__.py",
            "sale.py",
            "sale.xml",
            "view/sale_form.xml",
        ]

    else:
        artifacts = [
            "tryton.cfg",
            "__init__.py",
        ]

    return artifacts


def build_validation(target, change):

    """
    Build the validation section.
    """

    model = target["model"]

    field = change["field"]

    validation = {
        "model": model,
        "field_exists": field["name"],
        "field_type": field["type"],
        "module_dependency": target["module"],
        "view_contains_field": field["name"],
    }

    return validation




def create_feature_spec(user_query):

    documents = load_documents()

    target_name = extract_target_name(
        user_query
    )

    target = resolve_target(
        target_name,
        documents,
    )

    change = extract_field_details(
        user_query
    )

    implementation = build_implementation()

    ui = build_ui(change)

    artifacts = build_artifacts(target)

    validation = build_validation(target,change,)

    spec = {
        "feature": {
            "name": user_query
        },

        "target": target,

        "change": change,

        "implementation": implementation,

        "ui": ui,

        "artifacts": artifacts,

        "validation": validation,
    }

    return spec




if __name__ == "__main__":

    user_query = (
        "Add purchaser_notes field to Purchase model"
    )

    spec = create_feature_spec(
        user_query
    )

    print(spec)