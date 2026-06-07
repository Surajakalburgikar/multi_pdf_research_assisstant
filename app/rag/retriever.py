import faiss
import numpy as np
from typing import Any, Dict, List, Tuple
from app import config
from app.rag.embeddings import generate_embeddings
from app.utils.logger import log_error

class FAISSRetriever:
    """
    In-memory FAISS vector database.
    Contains index of chunk embeddings and keeps a parallel list of chunk metadata.
    """
    def __init__(self, dimension: int = config.EMBEDDING_DIMENSION) -> None:
        self.dimension: int = dimension
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner Product for Cosine Similarity (if normalized)
        self.metadata: List[Dict[str, Any]] = []

    def is_empty(self) -> bool:
        """
        Check if the retriever has any documents indexed.
        """
        return len(self.metadata) == 0

    def add_documents(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> None:
        """
        Add document chunks and their pre-generated embeddings to the FAISS index.
        """
        if not chunks or not embeddings:
            return
            
        if len(chunks) != len(embeddings):
            raise ValueError("The number of chunks must match the number of embeddings.")

        try:
            # Convert embeddings list to float32 numpy array
            vectors_np = np.array(embeddings, dtype=np.float32)
            
            # Normalize vectors for Cosine Similarity when using IndexFlatIP
            norms = np.linalg.norm(vectors_np, axis=1, keepdims=True)
            # Avoid division by zero
            norms[norms == 0] = 1.0
            normalized_vectors = vectors_np / norms

            # Add to index
            self.index.add(normalized_vectors)
            
            # Add metadata
            self.metadata.extend(chunks)
        except Exception as e:
            log_error("Failed to add vectors to FAISS index", e, {"chunks_count": len(chunks)})
            raise e

    def retrieve(self, query: str, top_k: int = config.RETRIEVAL_TOP_K) -> List[Dict[str, Any]]:
        """
        Embed the query and retrieve the top-k most relevant unique chunks.
        Applies deduplication on retrieved chunks.
        """
        if self.is_empty():
            return []

        try:
            # Generate query embedding
            query_embeddings = generate_embeddings([query], is_query=True)
            if not query_embeddings:
                return []
            
            query_vector = np.array(query_embeddings, dtype=np.float32)
            # Normalize query vector
            norm = np.linalg.norm(query_vector)
            if norm > 0:
                query_vector = query_vector / norm
                
            # Retrieve more than top_k to account for duplicates that will be filtered out
            search_k = min(len(self.metadata), top_k * 3)
            
            distances, indices = self.index.search(query_vector, search_k)
            
            # Flatten outputs
            flat_distances = distances[0]
            flat_indices = indices[0]
            
            seen_content = set()
            retrieved_chunks = []
            
            for score, idx in zip(flat_distances, flat_indices):
                if idx < 0 or idx >= len(self.metadata):
                    continue
                    
                chunk = self.metadata[idx]
                
                # Check for duplicates by chunk ID or text content
                chunk_id = chunk["chunk_id"]
                # Clean/strip text for comparison
                text_clean = chunk["text"].strip().lower()
                
                if chunk_id not in seen_content and text_clean not in seen_content:
                    seen_content.add(chunk_id)
                    seen_content.add(text_clean)
                    
                    # Store score inside the retrieved dictionary
                    chunk_with_score = chunk.copy()
                    chunk_with_score["score"] = float(score)
                    retrieved_chunks.append(chunk_with_score)
                    
                if len(retrieved_chunks) >= top_k:
                    break
                    
            return retrieved_chunks
        except Exception as e:
            log_error(f"Failed retrieving relevant documents for query: {query}", e)
            return []
