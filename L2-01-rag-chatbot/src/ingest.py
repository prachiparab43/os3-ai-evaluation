from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# -----------------------------
# Configuration
# -----------------------------
DOCS_PATH = Path("data/docs")
VECTOR_STORE_PATH = "src/vector_store"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


# -----------------------------
# Load PDF and TXT documents
# -----------------------------
def load_documents():
    documents = []

    for file_path in DOCS_PATH.iterdir():

        if file_path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(file_path))
            documents.extend(loader.load())

        elif file_path.suffix.lower() == ".txt":
            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )
            documents.extend(loader.load())

    return documents


# -----------------------------
# Main ingestion pipeline
# -----------------------------
def main():

    print("Loading documents...")

    documents = load_documents()

    if not documents:
        print("No PDF or TXT documents found in data/docs/")
        return

    print(f"Documents loaded: {len(documents)}")

    # Split documents into chunks
    print("Splitting documents...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(documents)

    print(f"Chunks created: {len(chunks)}")

    # Create local HuggingFace embeddings
    print("Creating embeddings...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Store embeddings in ChromaDB
    print("Storing in ChromaDB...")

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTOR_STORE_PATH
    )

    print("\nIngestion completed successfully!")
    print(f"Vector store saved at: {VECTOR_STORE_PATH}")


if __name__ == "__main__":
    main()