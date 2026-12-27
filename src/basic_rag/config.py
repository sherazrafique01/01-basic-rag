"""Settings in one place. Values come from .env (see .env.example) with safe defaults."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

CHROMA_DIR = PROJECT_ROOT / ".chroma"
COLLECTION = "olist_docs"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
TOP_K = 5

MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_TOKENS = 600  # answers are 2-5 sentences; this caps cost if the model rambles

# If even the closest chunk is farther than this, answer "I don't know" without calling
# Claude. Calibrated from the eval's top distances (answerable vs out-of-scope questions).
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE", "0.65"))

# Which files to index, and which folders never to look inside
FILE_TYPES = {".md", ".yml", ".sql"}
SKIP_DIRS = {
    ".git",
    ".github",
    ".venv",
    ".chroma",
    ".pytest_cache",
    ".ruff_cache",
    "target",
    "dbt_packages",
    "logs",
    "node_modules",
}


def kb_sources() -> list[Path]:
    """Folders to index, from KB_SOURCES (semicolon-separated, relative to the repo)."""
    raw = os.getenv("KB_SOURCES", "kb;../contract-first-lakehouse")
    return [(PROJECT_ROOT / part.strip()).resolve() for part in raw.split(";") if part.strip()]
