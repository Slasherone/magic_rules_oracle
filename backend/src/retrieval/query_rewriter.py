from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


QUERY_REWRITE_PROMPT = """\
You are a search query optimizer for a Magic: The Gathering Comprehensive Rules database.

Given the user's question (which may be in any language), generate exactly 3 English search queries
to find the most relevant rules in the document.

Rules:
1. Output ONLY the 3 queries, one per line, no numbering or bullets.
2. Each query should be 5-10 words, describing a specific game scenario or rule.
3. Each query should include BOTH the cause/situation AND the consequence/result.
4. Use precise MTG terminology as found in the official rules text.
5. Avoid overly generic terms; be specific about the game mechanic.

Examples of GOOD queries:
- "drawing from empty library loses the game"
- "attacking creature blocked must be tapped"
- "spell countered goes to graveyard"
- "creature takes damage equal to its toughness dies"

User question: {question}

Search queries:"""


def create_query_rewriter():
    """Create a runnable that rewrites a user question into English search queries.

    Returns a runnable that takes a question string and returns a list of search query strings.
    """
    prompt = ChatPromptTemplate.from_template(QUERY_REWRITE_PROMPT)
    llm = ChatGroq(model="qwen/qwen3.6-27b", temperature=0, reasoning_effort="none")

    chain = prompt | llm | StrOutputParser()

    def rewrite(question: str) -> list[str]:
        """Rewrite a user question into multiple English search queries."""
        result = chain.invoke({"question": question})
        queries = [q.strip() for q in result.strip().split("\n") if q.strip()]
        if question not in queries:
            queries.append(question)
        return queries

    return rewrite
