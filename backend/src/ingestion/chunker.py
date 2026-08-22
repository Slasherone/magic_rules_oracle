import re


# Section header pattern for MTG Comprehensive Rules
# Examples: "100. General", "101. The Magic Steps", "701. Spell Abilities"
SECTION_PATTERN = re.compile(
    r"^(\d{3})\.\s+(.+)", re.MULTILINE
)

# Subsection pattern: e.g. "100.1. These rules ..."
SUBSECTION_PATTERN = re.compile(
    r"^(\d{3}\.\d+)\.?\s+(.+)", re.MULTILINE
)


def extract_rule_metadata(text: str, page_number: int) -> dict:
    """Extract metadata from a chunk of MTG rules text.

    Returns dict with:
      - section_number: top-level section (e.g. "100")
      - section_title: section title (e.g. "General")
      - rule_numbers: comma-separated rule numbers found (e.g. "100.1,100.2")
      - page_number: source page
    """
    metadata = {
        "section_number": "",
        "section_title": "",
        "rule_numbers": [],
        "page": page_number,
    }

    section_match = SECTION_PATTERN.search(text)
    if section_match:
        metadata["section_number"] = section_match.group(1)
        metadata["section_title"] = section_match.group(2).strip()

    rule_matches = SUBSECTION_PATTERN.findall(text)
    metadata["rule_numbers"] = ",".join(r[0] for r in rule_matches)

    return metadata


def chunk_documents(pages: list[dict], chunk_size: int = 1500, chunk_overlap: int = 200) -> list[dict]:
    """Split documents into chunks while preserving metadata.

    Each chunk retains page number and any rule metadata found in the text.
    """
    chunks = []

    for page in pages:
        text = page["page_content"]
        page_number = page["metadata"].get("page", 0)

        start = 0
        while start < len(text):
            end = start + chunk_size

            # Try to break at paragraph boundary
            if end < len(text):
                last_newline = text.rfind("\n\n", start, end)
                if last_newline > start:
                    end = last_newline

            chunk_text = text[start:end].strip()
            if chunk_text:
                metadata = extract_rule_metadata(chunk_text, page_number)
                metadata["source"] = "MagicCompRules_20260807.pdf"
                metadata["page"] = page_number

                chunks.append({
                    "page_content": chunk_text,
                    "metadata": metadata,
                })

            start = end - chunk_overlap
            if start >= len(text):
                break

    return chunks
