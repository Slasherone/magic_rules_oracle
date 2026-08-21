from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from src.retrieval.query_rewriter import create_query_rewriter


GROUNDING_PROMPT = """\
Você é um assistente especializado em regras de Magic: The Gathering.

IMPORTANTE: Responda com base no contexto fornecido abaixo.
NÃO utilize conhecimento externo. NÃO invente regras que não estejam no documento.

Se o contexto não contiver nenhuma informação relacionada à pergunta, diga:
"Não encontrei informações suficientes no documento de regras fornecido para responder a essa pergunta."

Ao responder:
1. Use APENAS as regras e informações presentes no contexto.
2. Cite a(s) regra(s) ou seção(ões) do documento sempre que possível.
3. Seja preciso e direto.
4. Faça inferências razoáveis a partir das regras fornecidas (por exemplo, se o contexto diz "biblioteca vazia → perde o jogo", isso se aplica a qualquer situação em que o jogador não possa comprar).
5. Se a informação for parcial, indique o que foi encontrado e o que não foi encontrado.

Contexto recuperado do documento oficial:
{context}

Pergunta do usuário: {question}

Resposta fundamentada:"""


def create_rag_chain(retriever, k: int = 8):
    """Create a RAG chain with query rewriting and grounding prompt.

    Flow: question → rewrite queries → multi-query retrieval → context → LLM → answer.
    """
    prompt = ChatPromptTemplate.from_template(GROUNDING_PROMPT)
    llm = ChatGroq(model="qwen/qwen3.6-27b", temperature=0, reasoning_effort="none")
    rewrite = create_query_rewriter()

    def retrieve_context(question: str) -> str:
        """Rewrite question, retrieve with multiple queries, deduplicate, format."""
        queries = rewrite(question)

        seen_ids = set()
        all_docs = []
        for q in queries:
            results = retriever.invoke(q)
            for doc in results:
                doc_id = str(doc.metadata.get("page", "")) + "|" + doc.page_content[:100]
                if doc_id not in seen_ids:
                    seen_ids.add(doc_id)
                    all_docs.append(doc)

        all_docs = all_docs[:k]

        formatted = []
        for i, doc in enumerate(all_docs, 1):
            meta = doc.metadata
            rule_ref = ""
            if meta.get("rule_numbers"):
                rule_ref = f" [Regras: {meta['rule_numbers']}]"
            elif meta.get("section_number"):
                rule_ref = f" [Seção {meta['section_number']}: {meta.get('section_title', '')}]"

            formatted.append(
                f"--- Trecho {i}{rule_ref} (página {meta.get('page', '?')}) ---\n"
                f"{doc.page_content}\n"
            )
        return "\n".join(formatted)

    chain = (
        {"context": retrieve_context, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain
