import re
from typing import Dict, List
from app import config

def chunk_text_by_page(pages_data: List[Dict[str, any]]) -> List[Dict[str, any]]:
    """
    Split the page text into smaller chunks using a sliding window.
    Tracks metadata (document name, page number, chunk ID).
    
    Rules:
    - Chunk size: config.CHUNK_SIZE (1000 chars)
    - Chunk overlap: config.CHUNK_OVERLAP (200 chars)
    
    Attempts to align chunk boundaries with word spaces.
    """
    chunks: List[Dict[str, any]] = []
    chunk_size = config.CHUNK_SIZE
    overlap = config.CHUNK_OVERLAP
    
    for page in pages_data:
        text = page["text"]
        doc_name = page["document_name"]
        page_num = page["page_number"]
        
        text_len = len(text)
        
        # If the text is shorter than the chunk size, keep it as a single chunk
        if text_len <= chunk_size:
            chunk_id = f"{doc_name}_p{page_num}_c0"
            chunks.append({
                "text": text,
                "document_name": doc_name,
                "page_number": page_num,
                "chunk_id": chunk_id
            })
            continue
            
        start = 0
        chunk_idx = 0
        while start < text_len:
            end = start + chunk_size
            
            # If end is beyond the text length, take the rest of the text
            if end >= text_len:
                end = text_len
            else:
                # Attempt to find the nearest space to avoid cutting a word
                # Search backwards for a space within the last 50 characters of the window
                space_lookback = text.rfind(" ", end - 50, end)
                if space_lookback != -1:
                    end = space_lookback
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk_id = f"{doc_name}_p{page_num}_c{chunk_idx}"
                chunks.append({
                    "text": chunk_text,
                    "document_name": doc_name,
                    "page_number": page_num,
                    "chunk_id": chunk_id
                })
                chunk_idx += 1
                
            # FIX #6: Infinite loop prevention.
            # Always ensure the new start is strictly greater than the old
            # start, regardless of where word alignment placed `end`.
            # We advance by at least 1 character past the current start.
            new_start = end - overlap
            start = max(new_start, start + 1)

            if start >= text_len:
                break
                
    return chunks
