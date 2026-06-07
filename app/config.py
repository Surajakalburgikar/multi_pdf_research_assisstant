import os
from pathlib import Path
from typing import Set

# Base directory of the project
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Cache directory configuration
CACHE_DIR: Path = BASE_DIR / "app_cache"
EMBEDDINGS_CACHE_DIR: Path = CACHE_DIR / "embeddings"

# Ensure cache directories exist
CACHE_DIR.mkdir(exist_ok=True)
EMBEDDINGS_CACHE_DIR.mkdir(exist_ok=True)

# Gemini Model Settings
# FIX #1: "gemini-flash-latest" does not exist — causes 404 from the API on every question.
# Use the actual published model name below.
QA_MODEL_NAME: str = "gemini-2.5-flash-preview-05-20"
EMBEDDING_MODEL_NAME: str = "models/gemini-embedding-001"

# RAG Configuration
CHUNK_SIZE: int = 1000
CHUNK_OVERLAP: int = 200
RETRIEVAL_TOP_K: int = 5
CONTEXT_BUDGET_CHARACTERS: int = 6000

# Security and Upload Configurations
MAX_UPLOAD_FILES: int = 10
MAX_FILE_SIZE_MB: int = 20
MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS: Set[str] = {".pdf"}

# Rate Limiting Settings
RATE_LIMIT_HOURS: int = 1
RATE_LIMIT_MAX_REQUESTS: int = 10

# Vector Dimension for models/gemini-embedding-001
EMBEDDING_DIMENSION: int = 3072
