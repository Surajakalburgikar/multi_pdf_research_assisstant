import time
import sys
import google.api_core.exceptions
from typing import Callable, Any

def call_with_retry(func: Callable, *args, **kwargs) -> Any:
    """
    Executes the given function, retrying on rate limits (429 ResourceExhausted)
    or temporary service errors (503 ServiceUnavailable) with exponential backoff.
    """
    max_retries = 5
    delay = 2.0
    backoff_factor = 2.0
    
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except (google.api_core.exceptions.ResourceExhausted, google.api_core.exceptions.ServiceUnavailable) as e:
            if attempt == max_retries - 1:
                raise e
            print(
                f"[API Retry] Gemini API error ({e.__class__.__name__}). "
                f"Retrying in {delay:.1f}s (attempt {attempt + 1}/{max_retries})...",
                file=sys.stderr
            )
            time.sleep(delay)
            delay *= backoff_factor
        except Exception as e:
            err_str = str(e)
            # Check for generic rate limit indicators in string form
            if any(indicator in err_str.lower() for indicator in ["429", "quota", "resourceexhausted", "503", "unavailable"]):
                if attempt == max_retries - 1:
                    raise e
                print(
                    f"[API Retry] Detected rate limit or service error in exception message. "
                    f"Retrying in {delay:.1f}s (attempt {attempt + 1}/{max_retries})...",
                    file=sys.stderr
                )
                time.sleep(delay)
                delay *= backoff_factor
            else:
                raise e
