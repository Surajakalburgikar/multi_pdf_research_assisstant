import os
import re
import unicodedata

def sanitize_filename(filename: str) -> str:
    """
    Sanitize the filename to prevent directory traversal attacks, 
    command injection, or filesystem issues.
    
    1. Normalize unicode characters
    2. Remove path directory components (keep only basename)
    3. Allow only alphanumeric characters, underscores, hyphens, and dots.
    """
    # Get only the base name of the file
    basename = os.path.basename(filename)
    
    # Normalize unicode characters (e.g. converting accented chars to standard)
    normalized = unicodedata.normalize('NFKD', basename).encode('ascii', 'ignore').decode('ascii')
    
    # Remove any characters that are not alphanumeric, spaces, periods, underscores, or hyphens
    sanitized = re.sub(r'[^a-zA-Z0-9._\s-]', '', normalized)
    
    # Replace whitespace characters with single underscores
    sanitized = re.sub(r'\s+', '_', sanitized)

    # Collapse consecutive dots into a single dot to prevent path traversal attempts like '..'
    sanitized = re.sub(r'\.+', '.', sanitized)
    
    # Prevent leading dots/slashes that could be dangerous (e.g., .hidden files or path parts)
    sanitized = sanitized.lstrip('.')
    
    # If the resulting filename is empty, provide a fallback
    if not sanitized:
        sanitized = "unnamed_document.pdf"
        
    return sanitized
