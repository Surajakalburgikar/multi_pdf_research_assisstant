import os
from typing import List, Tuple
from app import config

def validate_uploaded_file(file_name: str, file_size: int, file_type: str) -> Tuple[bool, str]:
    """
    Validate a single uploaded file.
    Checks:
    1. File extension is .pdf
    2. File type is application/pdf
    3. File size is within limits (config.MAX_FILE_SIZE_BYTES)
    
    Returns:
        (is_valid, error_message)
    """
    # Check extension
    _, ext = os.path.splitext(file_name)
    if ext.lower() not in config.ALLOWED_EXTENSIONS:
        return False, f"File '{file_name}' rejected: Only PDF files are allowed."
        
    # Check MIME type
    if file_type != "application/pdf":
        return False, f"File '{file_name}' rejected: Invalid PDF content type."

    # Check size
    if file_size > config.MAX_FILE_SIZE_BYTES:
        return False, f"File '{file_name}' rejected: Exceeds the maximum allowed size of {config.MAX_FILE_SIZE_MB}MB."

    return True, ""

def validate_upload_count(current_count: int, incoming_count: int) -> Tuple[bool, str]:
    """
    Validate that total uploads don't exceed MAX_UPLOAD_FILES.
    """
    if current_count + incoming_count > config.MAX_UPLOAD_FILES:
        return False, f"Upload limit exceeded: You can upload a maximum of {config.MAX_UPLOAD_FILES} files in total."
    return True, ""
