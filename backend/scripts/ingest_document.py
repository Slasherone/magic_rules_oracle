import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.ingestion.pipeline import ingest_pdf
from src.utils.config import PDF_PATH, VECTORSTORE_DIR


def main():
    parser = argparse.ArgumentParser(
        description="Ingestao do PDF de regras no ChromaDB (PDF -> chunks -> embeddings -> vectorstore)"
    )
    parser.add_argument(
        "--pdf",
        default=str(PDF_PATH),
        help="Caminho do PDF de origem (padrao: data/MagicCompRules_20260807.pdf)",
    )
    parser.add_argument(
        "--out",
        default=str(VECTORSTORE_DIR),
        help="Diretorio de saida do vectorstore (padrao: vectorstore/ na raiz do projeto)",
    )
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    out_dir = Path(args.out)

    if not pdf_path.exists():
        print(f"ERRO: PDF nao encontrado: {pdf_path}")
        sys.exit(1)

    if (out_dir / "chroma.sqlite3").exists():
        print(f"ERRO: o diretorio '{out_dir}' ja contem um vectorstore.")
        print("O ChromaDB acumula vetores em vez de substituir, gerando duplicados.")
        print("Para regenerar: apague o diretorio existente manualmente ou use --out com outro caminho.")
        sys.exit(1)

    print("=== Magic: The Gathering Rules - Ingestao ===\n")
    print(f"PDF: {pdf_path}")
    print(f"Vector Store: {out_dir}\n")

    vectorstore = ingest_pdf(pdf_path, out_dir)

    print("\nIngestao concluida com sucesso!")
    print(f"Total de vetores: {vectorstore._collection.count()}")


if __name__ == "__main__":
    main()
