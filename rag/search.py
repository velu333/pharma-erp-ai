from pathlib import Path

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


VECTOR_DB = (
    Path(__file__).parent.parent
    / "vector_db"
)


def main():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory=str(VECTOR_DB),
        embedding_function=embeddings
    )

    query = "How can we extend the sale module with PO reference?"

    results = db.similarity_search(
        query,
        k=3
    )

    print("\nRetrieved information:\n")

    for result in results:
        print("----------------------")
        print(result.page_content)


if __name__ == "__main__":
    main()