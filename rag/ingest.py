from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


STORY_FILE = (
    Path(__file__).parent.parent
    / "implementation_stories"
    / "sale"
    / "SALE_PO_REFERENCE_001.md"
)

VECTOR_DB = (
    Path(__file__).parent.parent
    / "vector_db"
)


def main():
    print(f"Loading: {STORY_FILE}")

    loader = TextLoader(
        str(STORY_FILE),
        encoding="utf-8"
    )

    documents = loader.load()

    print(f"Documents loaded: {len(documents)}")


    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    print(f"Chunks created: {len(chunks)}")


    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


    db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(VECTOR_DB)
    )

    db.persist()

    print("Vectorization completed successfully")


if __name__ == "__main__":
    main()