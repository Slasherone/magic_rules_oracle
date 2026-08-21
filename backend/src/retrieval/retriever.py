from pathlib import Path
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from src.utils.config import VECTORSTORE_DIR


def load_vectorstore(persist_dir: str | Path = VECTORSTORE_DIR) -> Chroma:
    """Load an existing ChromaDB vector store."""
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    return Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
    )


def get_retriever(vectorstore: Chroma, k: int = 5):
    """Get a similarity search retriever from the vector store.

    Args:
        vectorstore: Chroma instance
        k: number of documents to retrieve
    """
    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k},
    )
