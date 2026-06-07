import json
import pickle
import hashlib
from typing import Any, Dict, List, Optional, Tuple
from app import config
from app.utils.logger import log_error

def get_file_hash(file_bytes: bytes) -> str:
    """
    Compute SHA-256 hash of a file's bytes.
    """
    hasher = hashlib.sha256()
    hasher.update(file_bytes)
    return hasher.hexdigest()

def get_cached_embeddings(file_hash: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve cached chunks and embeddings for a PDF by its content hash.
    Returns:
        Dict with keys: 'chunks' (List[Dict]) and 'embeddings' (np.ndarray or List[List[float]])
        or None if not cached.
    """
    model_suffix = config.EMBEDDING_MODEL_NAME.replace('/', '_')
    cache_path = config.EMBEDDINGS_CACHE_DIR / f"{file_hash}_{model_suffix}.pkl"
    if cache_path.exists():
        try:
            with open(cache_path, "rb") as f:
                data = pickle.load(f)
                return data
        except Exception as e:
            log_error(f"Failed to read embeddings cache for {file_hash}", e)
    return None

def save_cached_embeddings(file_hash: str, chunks: List[Dict[str, Any]], embeddings: Any) -> None:
    """
    Cache chunks and embeddings for a PDF.
    """
    model_suffix = config.EMBEDDING_MODEL_NAME.replace('/', '_')
    cache_path = config.EMBEDDINGS_CACHE_DIR / f"{file_hash}_{model_suffix}.pkl"
    try:
        data = {
            "chunks": chunks,
            "embeddings": embeddings
        }
        with open(cache_path, "wb") as f:
            pickle.dump(data, f)
    except Exception as e:
        log_error(f"Failed to save embeddings cache for {file_hash}", e)

def _get_question_cache_key(question: str, active_file_hashes: List[str]) -> str:
    """
    Generate a unique cache key based on the question and sorted active file hashes.
    """
    sorted_hashes = sorted(active_file_hashes)
    combined = f"{question.strip().lower()}:{','.join(sorted_hashes)}"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()

def get_cached_answer(question: str, active_file_hashes: List[str]) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    """
    Retrieve cached answer and retrieved sources if they exist for this exact question and active document set.
    """
    if not active_file_hashes:
        return None
        
    cache_path = config.CACHE_DIR / "questions_cache.json"
    if not cache_path.exists():
        return None

    try:
        key = _get_question_cache_key(question, active_file_hashes)
        with open(cache_path, "r", encoding="utf-8") as f:
            cache_data = json.load(f)
            if key in cache_data:
                entry = cache_data[key]
                return entry["answer"], entry["sources"]
    except Exception as e:
        log_error("Failed to read question cache", e)
    return None

def save_cached_answer(question: str, active_file_hashes: List[str], answer: str, sources: List[Dict[str, Any]]) -> None:
    """
    Save answer and sources in the persistent question cache.
    """
    if not active_file_hashes:
        return
        
    cache_path = config.CACHE_DIR / "questions_cache.json"
    cache_data = {}
    
    if cache_path.exists():
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
        except Exception as e:
            log_error("Failed to read existing question cache during save, recreating it", e)

    try:
        key = _get_question_cache_key(question, active_file_hashes)
        cache_data[key] = {
            "question": question,
            "active_file_hashes": active_file_hashes,
            "answer": answer,
            "sources": sources
        }
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        log_error("Failed to save question cache", e)
