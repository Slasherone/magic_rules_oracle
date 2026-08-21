import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.utils.config import ENV_PATH, VECTORSTORE_DIR, FRONTEND_DIR

load_dotenv(ENV_PATH)

rag_chain = None
retriever = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag_chain, retriever
    if VECTORSTORE_DIR.exists():
        from src.retrieval.retriever import load_vectorstore, get_retriever
        from src.agent.chain import create_rag_chain

        vectorstore = load_vectorstore(VECTORSTORE_DIR)
        retriever = get_retriever(vectorstore, k=8)
        rag_chain = create_rag_chain(retriever, k=17)

        if not os.getenv("GROQ_API_KEY"):
            print(
                "WARNING: GROQ_API_KEY não definida. "
                "Defina a variável de ambiente GROQ_API_KEY — /api/ask falhará sem ela."
            )
        print("RAG chain loaded.")
    else:
        print("WARNING: vectorstore not found. /api/ask will not work.")
    yield


app = FastAPI(title="MTG Rules Oracle", version="0.1.0", lifespan=lifespan)

# Produção: defina ALLOWED_ORIGINS (ex.: "https://app.dominio.com,https://www.dominio.com").
# Local: qualquer porta de localhost/127.0.0.1 continua funcionando sem configuração.
_allowed_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "vectorstore_ready": rag_chain is not None,
    }


@app.get("/api/suggested")
def suggested():
    questions = [
        "Quantos jogadores participam de uma partida normal?",
        "O que é a Zona de Comando?",
        "Como funciona a pilha de habilidades?",
        "O que é uma carta de permanente?",
        "Como é determinado o vencedor em multiplayer?",
    ]
    return {"questions": questions}


@app.post("/api/ask")
def ask(req: AskRequest):
    if rag_chain is None:
        return {"answer": "Backend não inicializado. Vector store ausente.", "is_refusal": True, "sources": []}

    from src.utils.text import strip_thinking, is_refusal

    raw = rag_chain.invoke(req.question)
    answer = strip_thinking(raw)
    refusal = is_refusal(answer)

    sources = []
    if retriever is not None:
        docs = retriever.invoke(req.question)
        for doc in docs:
            meta = doc.metadata
            rule_ref = ""
            if meta.get("rule_numbers"):
                rule_ref = f"Regras: {meta['rule_numbers']}"
            elif meta.get("section_number"):
                rule_ref = f"Seção {meta['section_number']}: {meta.get('section_title', '')}"
            sources.append({
                "page": meta.get("page", "?"),
                "rule_ref": rule_ref,
            })

    return {"answer": answer, "is_refusal": refusal, "sources": sources}


app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/")
def serve_frontend():
    return FileResponse(str(FRONTEND_DIR / "index.html"))
