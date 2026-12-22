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


    query = """
    How do I extend the Tryton sale module
    to add a PO reference field?
    """


    results = db.similarity_search(
        query,
        k=5
    )


    print("\nRetrieved context:\n")


    for result in results:

        print("=" * 60)

        print(
            result.metadata
        )

        print(
            result.page_content[:1000]
        )


if __name__ == "__main__":
    main()