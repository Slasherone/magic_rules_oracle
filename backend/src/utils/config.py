from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
VECTORSTORE_DIR = PROJECT_ROOT / "vectorstore"
DATA_DIR = PROJECT_ROOT / "data"
PDF_PATH = DATA_DIR / "MagicCompRules_20260807.pdf"
ENV_PATH = PROJECT_ROOT / ".env"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"
WALLPAPER_DIR = ASSETS_DIR / "wallpaper"
