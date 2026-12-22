import io
import sys

from retriever import retrieve_documents, score_document


def main():

    # Fix Windows Unicode output
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer,
        encoding="utf-8",
    )

    query = """
    How to extend sale order with customer reference field?
    """
    

    results = retrieve_documents(query)

    for i, doc in enumerate(results, 1):

        print("\n====================")
        print(f"Result {i}")
        print("====================")

        print("Score:")
        print(score_document(doc,query))

        print("\nSource:")
        print(doc.metadata)

        print("\nContent:")
        print(doc.page_content[:500])


if __name__ == "__main__":
    main()