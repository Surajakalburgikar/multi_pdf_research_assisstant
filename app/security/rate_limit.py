import time
from typing import List, Tuple
import streamlit as st
from app import config

# Key for storing request timestamps in streamlit session state
TIMESTAMPS_KEY = "rate_limit_timestamps"

def init_rate_limiter() -> None:
    """
    Initialize rate limiting storage in session state if not present.
    """
    if TIMESTAMPS_KEY not in st.session_state:
        st.session_state[TIMESTAMPS_KEY] = []

def get_remaining_requests() -> int:
    """
    Calculate the number of remaining requests for the current hour.
    """
    init_rate_limiter()
    now = time.time()
    one_hour_ago = now - (config.RATE_LIMIT_HOURS * 3600)
    
    # Filter out timestamps older than one hour
    st.session_state[TIMESTAMPS_KEY] = [
        t for t in st.session_state[TIMESTAMPS_KEY] if t > one_hour_ago
    ]
    
    used_requests = len(st.session_state[TIMESTAMPS_KEY])
    remaining = max(0, config.RATE_LIMIT_MAX_REQUESTS - used_requests)
    return remaining

def check_rate_limit() -> Tuple[bool, int]:
    """
    Check if the user is allowed to make a request.
    Returns:
        (is_allowed: bool, remaining_requests: int)
    """
    remaining = get_remaining_requests()
    is_allowed = remaining > 0
    return is_allowed, remaining

def record_request() -> None:
    """
    Record a new request by appending the current timestamp.
    """
    init_rate_limiter()
    st.session_state[TIMESTAMPS_KEY].append(time.time())
