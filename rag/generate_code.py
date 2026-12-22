from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM


BASE_DIR = Path(__file__).parent.parent

VECTOR_DB = BASE_DIR / "vector_db"

PROMPT_FILE = (
    BASE_DIR
    / "rag"
    / "prompts"
    / "tryton_developer_prompt.txt"
)


def retrieve_context(query):

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory=str(VECTOR_DB),
        embedding_function=embeddings,
    )

    docs = db.similarity_search(
        query,
        k=5,
    )

    context = ""

    for doc in docs:
        context += (
            f"\n\nSOURCE: {doc.metadata.get('file_name')}\n"
        )
        context += doc.page_content

    return context


def build_prompt(requirement):

    context = retrieve_context(requirement)

    template = PROMPT_FILE.read_text(
        encoding="utf-8"
    )

    prompt = template.replace(
        "{business_requirement}",
        requirement,
    )

    prompt = prompt.replace(
        "{context}",
        context,
    )

    return prompt


def main():

    requirement = input(
        "Requirement: "
    )

    prompt = build_prompt(
        requirement
    )

    llm = OllamaLLM(
        model="qwen2.5-coder:1.5b"
    )

    print("\nGenerating...\n")

    answer = llm.invoke(
        prompt
    )

    print(answer)


if __name__ == "__main__":
    main()