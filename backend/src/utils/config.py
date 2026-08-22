from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PDF_PATH = DATA_DIR / "MagicCompRules_20260807.pdf"
VECTORSTORE_DIR = PROJECT_ROOT / "vectorstore"
ENV_PATH = PROJECT_ROOT / ".env"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
