from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
VECTORSTORE_DIR = PROJECT_ROOT / "vectorstore"
ENV_PATH = PROJECT_ROOT / ".env"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
