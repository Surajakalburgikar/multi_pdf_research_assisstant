import io
from typing import Dict, List
import pypdf
from app.utils.logger import log_error

def extract_text_from_pdf(file_bytes: bytes, file_name: str) -> List[Dict[str, any]]:
    """
    Extract text page-by-page from PDF file bytes.
    Tracks document name and 1-based page number.
    
    Returns:
        List of dicts, where each dict has:
        - "text": extracted text of the page
        - "document_name": name of the PDF
        - "page_number": 1-based page index
    """
    pages_data: List[Dict[str, any]] = []
    
    try:
        # Load PDF from bytes stream
        pdf_stream = io.BytesIO(file_bytes)
        reader = pypdf.PdfReader(pdf_stream)
        
        for idx, page in enumerate(reader.pages):
            page_num = idx + 1
            try:
                text = page.extract_text()
                if text:
                    text_stripped = text.strip()
                    if text_stripped:
                        pages_data.append({
                            "text": text_stripped,
                            "document_name": file_name,
                            "page_number": page_num
                        })
            except Exception as page_err:
                # Log page extraction error but continue with other pages
                log_error(
                    msg=f"Failed to extract text from page {page_num} of {file_name}",
                    error=page_err,
                    context={"document_name": file_name, "page_number": page_num}
                )
    except Exception as pdf_err:
        log_error(
            msg=f"Critical failure reading PDF {file_name}",
            error=pdf_err,
            context={"document_name": file_name}
        )
        # Return whatever was parsed before the failure, or empty list if it failed immediately
        
    return pages_data
