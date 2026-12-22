from rag.intent.feature_parser import create_feature_spec

from rag.intent.feature_parser import create_feature_spec
from rag.ingest_all import load_folder, split_python_document
from pathlib import Path



def main():

    user_query = (
        "Add customer_order_ref field to Sale model"
    )

    spec = create_feature_spec(
        user_query
    )

    print(spec)




folder = Path("source/tryton")


documents = load_folder(
    folder,
    "tryton_source"
)


class_documents = []

for doc in documents:

    chunks = split_python_document(doc)

    class_documents.extend(chunks)


for doc in class_documents:

    print(doc.metadata)

if __name__ == "__main__":
    main()