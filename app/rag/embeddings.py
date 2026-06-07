import os
from typing import List, Optional
import google.generativeai as genai
from app import config
from app.utils.logger import log_error
from app.utils.api_retry import call_with_retry

# Configure genai client once at import time if API key is available
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

def get_embedding_client() -> bool:
    """
    Ensure client is configured correctly before calling APIs.
    Allows dynamic configuration in case the key is added during runtime.
    """
    # Check if configured
    if not os.getenv("GEMINI_API_KEY"):
        return False
    # Always re-configure if key changes or hasn't been set in the SDK
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    return True

def generate_embeddings(texts: List[str], is_query: bool = False) -> List[List[float]]:
    """
    Generate vector embeddings for a list of texts using text-embedding-004.
    Batches requests to prevent exceeding API limits (max 100 per call).
    
    Args:
        texts: List of strings to embed.
        is_query: If True, uses task_type='retrieval_query', else 'retrieval_document'.
    """
    if not texts:
        return []
        
    if not get_embedding_client():
        raise ValueError("GEMINI_API_KEY environment variable is missing. Please set it in your environment or secrets.")

    task_type = "retrieval_query" if is_query else "retrieval_document"
    embeddings: List[List[float]] = []
    
    # Gemini embed_content supports batches of up to 100 texts
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        try:
            response = call_with_retry(
                genai.embed_content,
                model=config.EMBEDDING_MODEL_NAME,
                content=batch,
                task_type=task_type
            )
            # Response['embedding'] is a list of embeddings
            if "embedding" in response:
                embeddings.extend(response["embedding"])
            else:
                raise KeyError("Embedding key missing from response")
        except Exception as e:
            log_error(
                msg=f"Failed to generate embeddings batch {i // batch_size + 1}",
                error=e,
                context={"batch_length": len(batch), "is_query": is_query}
            )
            raise e

    return embeddings
