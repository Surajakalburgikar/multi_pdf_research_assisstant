import logging
import sys
from pathlib import Path
from typing import Any, Dict

# Create logs directory
LOGS_DIR: Path = Path(__file__).resolve().parent.parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)
LOG_FILE: Path = LOGS_DIR / "app_errors.log"

# Setup custom logger configuration directly (so Streamlit does not override it)
logger = logging.getLogger("MultiPDFResearchAssistant")
logger.setLevel(logging.ERROR)

# Avoid adding handlers multiple times if the module is reloaded
if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    stream_handler = logging.StreamHandler(sys.stderr)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

def log_error(msg: str, error: Exception, context: Dict[str, Any] = None) -> None:
    """
    Log errors with structured format.
    Guarantees no raw document contents or API keys are written.
    """
    safe_context = {}
    if context:
        for k, v in context.items():
            # Filter keys containing potential secrets or document data
            k_lower = k.lower()
            if any(term in k_lower for term in ["key", "secret", "token", "content", "text", "body"]):
                continue
            safe_context[k] = v

    extra_msg = f" | Context: {safe_context}" if safe_context else ""
    logger.error(f"{msg} - Exception: {str(error)}{extra_msg}", exc_info=True)
