from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from src.ingestion.chunker import chunk_documents
from src.ingestion.loader import clean_text, load_pdf
from src.utils.config import VECTORSTORE_DIR

EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def ingest_pdf(pdf_path: str | Path, persist_dir: str | Path = VECTORSTORE_DIR) -> Chroma:
    """Full ingestion pipeline: PDF -> clean -> chunk -> embeddings -> ChromaDB.

    Returns the Chroma vector store instance.
    """
    pdf_path = Path(pdf_path)
    persist_dir = Path(persist_dir)

    # Load
    print(f"Loading PDF: {pdf_path}")
    pages = load_pdf(pdf_path)

    # Clean
    for page in pages:
        page["page_content"] = clean_text(page["page_content"])

    # Chunk
    print("Chunking documents...")
    chunks = chunk_documents(pages)
    print(f"Created {len(chunks)} chunks")

    source_name = pdf_path.name
    for chunk in chunks:
        chunk["metadata"]["source"] = source_name

    # Embeddings
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # Vector store
    print(f"Creating vector store in: {persist_dir}")
    vectorstore = Chroma.from_documents(
        documents=[
            Document(
                page_content=c["page_content"],
                metadata=c["metadata"],
            )
            for c in chunks
        ],
        embedding=embeddings,
        persist_directory=str(persist_dir),
    )

    print(f"Vector store created with {vectorstore._collection.count()} vectors")
    return vectorstore
