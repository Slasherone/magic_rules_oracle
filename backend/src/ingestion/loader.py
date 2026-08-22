import re
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader


def load_pdf(pdf_path: str | Path) -> list[dict]:
    """Load PDF and extract text with metadata.

    Returns list of dicts with keys: page_content, metadata.
    """
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()

    results = []
    for doc in documents:
        results.append({
            "page_content": doc.page_content,
            "metadata": doc.metadata,
        })

    return results


def clean_text(text: str) -> str:
    """Clean extracted PDF text.

    - Strip leading/trailing whitespace from each line
    - Collapse 3+ newlines into 2
    """
    lines = text.split("\n")
    cleaned_lines = [line.strip() for line in lines]

    text = "\n".join(cleaned_lines)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
