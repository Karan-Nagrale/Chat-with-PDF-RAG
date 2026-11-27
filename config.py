import os
from pathlib import Path

from dotenv import load_dotenv


# Project Base Directory
BASE_DIR = Path(__file__).resolve().parent


# Load Environment Variables
load_dotenv(BASE_DIR / ".env")


class Config:

    # Flask Configuration
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"

    # Upload Configuration
    UPLOAD_FOLDER = BASE_DIR / "uploads"

    MAX_CONTENT_LENGTH = 25 * 1024 * 1024

    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}

    # Ollama Configuration
    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    CHAT_MODEL = os.getenv(
        "CHAT_MODEL",
        "llama3.2"
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "nomic-embed-text"
    )

    # RAG Configuration
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))

    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))

    TOP_K = int(os.getenv("TOP_K", 3))

    # ChromaDB Configuration
    CHROMA_DB_PATH = BASE_DIR / "chroma_store"

    COLLECTION_NAME = os.getenv(
        "COLLECTION_NAME",
        "documents"
    )


# Create Required Directories
Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

Config.CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)