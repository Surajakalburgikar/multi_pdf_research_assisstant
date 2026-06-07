import os
import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Inject Streamlit secrets into environment variables if available (for Streamlit Cloud)
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    # Handle environment where st.secrets is not initialized or throws on access
    pass

import sys
from pathlib import Path
# Add the project root to the python path so imports of 'app' work correctly
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app import config
from app.security.validation import validate_uploaded_file, validate_upload_count
from app.security.sanitization import sanitize_filename
from app.security.rate_limit import check_rate_limit, record_request, get_remaining_requests
from app.utils.cache import get_file_hash, get_cached_embeddings, save_cached_embeddings, get_cached_answer, save_cached_answer
from app.utils.logger import log_error
from app.rag.loader import extract_text_from_pdf
from app.rag.chunker import chunk_text_by_page
from app.rag.embeddings import generate_embeddings
from app.rag.retriever import FAISSRetriever
from app.rag.qa import answer_question

# Set up page configurations
st.set_page_config(
    page_title="Multi-PDF Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium UI styling configuration
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Outfit:wght@300;400;500;600;700&display=swap');
    
    :root {
        --background-color: #F2F2F0;
        --text-color: #1A1A1A;
        --accent-color: #4A90D9;
        --sidebar-background: #E8E8E5;
        --font-family: 'DM Sans', 'Outfit', sans-serif;
    }

    /* Global styling overrides */
    html, body, [data-testid="stAppViewContainer"], .stApp, [data-testid="stHeader"] {
        background-color: var(--background-color) !important;
        color: var(--text-color) !important;
        font-family: var(--font-family) !important;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"], .stSidebar, [data-testid="stSidebar"] > div {
        background-color: var(--sidebar-background) !important;
    }

    /* Typography styling overrides */
    h1, h2, h3, h4, h5, h6, p, span, label, li, a, div {
        font-family: var(--font-family) !important;
        color: var(--text-color);
    }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {
        color: #1A1A1A !important;
    }

    /* Flat Button styling */
    .stButton > button, .stButton button {
        background-color: #1A1A1A !important;
        color: #FFFFFF !important;
        border: 1px solid #1A1A1A !important;
        border-radius: 0px !important;
        box-shadow: none !important;
        font-family: var(--font-family) !important;
        transition: background-color 0.2s ease, border-color 0.2s ease;
        width: 100%;
    }
    .stButton > button:hover, .stButton button:hover {
        background-color: var(--accent-color) !important;
        border-color: var(--accent-color) !important;
        color: #FFFFFF !important;
    }

    /* Flat input fields styling */
    .stTextInput input, .stTextArea textarea, .stNumberInput input, div[data-baseweb="input"] input, input, textarea {
        border-radius: 0px !important;
        box-shadow: none !important;
        border: 1px solid #1A1A1A !important;
        background-color: #FFFFFF !important;
        color: var(--text-color) !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus, div[data-baseweb="input"]:focus-within {
        border-color: var(--accent-color) !important;
        box-shadow: none !important;
    }

    /* Selectbox dropdown overrides */
    div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border: 1px solid #1A1A1A !important;
        border-radius: 0px !important;
    }
    div[data-baseweb="select"] * {
        color: #1A1A1A !important;
        background-color: transparent !important;
    }
    
    /* Popover menu options */
    div[data-baseweb="popover"], [data-baseweb="popover"] ul, [data-baseweb="popover"] li {
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
    }
    [data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {
        background-color: #E8E8E5 !important;
        color: #1A1A1A !important;
    }

    /* Chat input styling */
    [data-testid="stChatInput"] {
        border-radius: 0px !important;
        box-shadow: none !important;
        border: 1px solid #1A1A1A !important;
        background-color: #FFFFFF !important;
        padding: 0.5rem !important;
    }
    [data-testid="stChatInput"] textarea {
        border-radius: 0px !important;
        border: none !important;
        box-shadow: none !important;
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
    }
    [data-testid="stChatInput"] button {
        background-color: transparent !important;
        color: #1A1A1A !important;
        border: none !important;
    }

    /* Chat bubble styling */
    [data-testid="stChatMessage"] {
        background-color: #FFFFFF !important;
        border: 1px solid #1A1A1A !important;
        border-radius: 0px !important;
        box-shadow: none !important;
        color: #1A1A1A !important;
        margin-bottom: 1rem !important;
        padding: 1rem !important;
    }
    [data-testid="stChatMessage"] * {
        color: #1A1A1A !important;
        background-color: transparent !important;
    }
    [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] span, [data-testid="stChatMessage"] li {
        color: #1A1A1A !important;
    }

    /* File uploader styling */
    [data-testid="stFileUploader"] {
        border: 1px dashed #1A1A1A !important;
        border-radius: 0px !important;
        background-color: #FFFFFF !important;
        padding: 10px !important;
    }
    [data-testid="stFileUploader"] section {
        background-color: #FFFFFF !important;
        border-radius: 0px !important;
        border: none !important;
    }
    [data-testid="stFileUploader"] section * {
        color: #1A1A1A !important;
        background-color: transparent !important;
    }
    [data-testid="stFileUploader"] button {
        background-color: #1A1A1A !important;
        color: #FFFFFF !important;
        border-radius: 0px !important;
        border: 1px solid #1A1A1A !important;
    }

    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #FFFFFF !important;
        border: 1px solid #1A1A1A !important;
        border-radius: 0px !important;
        color: #1A1A1A !important;
    }
    .streamlit-expanderContent {
        background-color: #FFFFFF !important;
        border-left: 1px solid #1A1A1A !important;
        border-right: 1px solid #1A1A1A !important;
        border-bottom: 1px solid #1A1A1A !important;
        border-radius: 0px !important;
    }

    /* Notification and Alert blocks styling */
    [data-testid="stNotification"] {
        border-radius: 0px !important;
        border: 1px solid #1A1A1A !important;
        box-shadow: none !important;
    }

    /* Custom Header container */
    .header-container {
        padding: 1.5rem 0rem;
        background-color: #1A1A1A;
        border-radius: 0px;
        color: #F2F2F0;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: none;
    }
    
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
        color: #FFFFFF !important;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
        color: #FFFFFF !important;
    }

    /* Custom Sidebar Card styling */
    .sidebar-card {
        background: #FFFFFF;
        padding: 1.25rem;
        border-radius: 0px;
        box-shadow: none;
        margin-bottom: 1.25rem;
        border: 1px solid #1A1A1A;
        border-left: 5px solid var(--accent-color);
    }
    
    .sidebar-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1A1A1A !important;
        margin-bottom: 0.75rem;
    }
    
    /* Document status item list styling */
    .doc-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.5rem 0.75rem;
        background: #FFFFFF;
        border: 1px solid #1A1A1A;
        border-radius: 0px;
        margin-bottom: 0.5rem;
        font-size: 0.85rem;
    }
    
    .doc-name {
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 180px;
        color: #1A1A1A !important;
    }
    
    .doc-badge {
        padding: 2px 6px;
        border-radius: 0px;
        font-size: 0.75rem;
        font-weight: 600;
        border: 1px solid #1A1A1A;
    }
    
    .badge-cached {
        background-color: var(--sidebar-background);
        color: var(--text-color);
    }
    
    .badge-processed {
        background-color: var(--accent-color);
        color: #FFFFFF;
    }

    /* Custom Source block styling */
    .source-block {
        background-color: #FFFFFF;
        border: 1px solid #1A1A1A;
        border-radius: 0px;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 5px solid var(--accent-color);
    }
    
    .source-header {
        font-size: 0.85rem;
        color: #6C6C6C;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .source-text {
        font-size: 0.9rem;
        color: var(--text-color);
        line-height: 1.5;
        font-style: italic;
    }

    /* Custom Metric value displays */
    .metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: var(--text-color);
    }
    
    /* Custom Empty state styling */
    .empty-state {
        background-color: var(--sidebar-background);
        border: 1px solid #1A1A1A;
        border-radius: 0px;
        padding: 3rem;
        text-align: center;
        margin-top: 2rem;
    }
    
    .empty-icon {
        font-size: 3.5rem;
        color: #6C6C6C;
        margin-bottom: 1rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Session States
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "processed_files" not in st.session_state:
    st.session_state.processed_files = {}  # sha256 -> {"name": str, "chunks": list, "embeddings": list, "cached": bool}
if "retriever" not in st.session_state:
    st.session_state.retriever = FAISSRetriever()

def rebuild_retriever() -> None:
    """
    Rebuilds the active FAISS index from the processed files stored in session state.
    Called when a document is uploaded, updated, or removed.
    """
    new_retriever = FAISSRetriever()
    all_chunks = []
    all_embeddings = []
    
    for file_info in st.session_state.processed_files.values():
        all_chunks.extend(file_info["chunks"])
        all_embeddings.extend(file_info["embeddings"])
        
    if all_chunks and all_embeddings:
        new_retriever.add_documents(all_chunks, all_embeddings)
        
    st.session_state.retriever = new_retriever

# --- SIDEBAR: Upload & Status ---
with st.sidebar:
    st.markdown(
        f'<div class="sidebar-card">'
        f'<div class="sidebar-title">🔬 System Status</div>'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Check Gemini API Key
    api_key_set = bool(os.getenv("GEMINI_API_KEY"))
    if not api_key_set:
        st.error("⚠️ Gemini API Key is missing. Set GEMINI_API_KEY in your env or Streamlit secrets.")
    else:
        st.success("✅ Gemini API connected")
        
    # Model Selector Card
    selected_model_label = st.selectbox(
        "QA Generation Model",
        options=["Gemini 3.1 Flash Lite", "Gemini 2.5 Flash Lite"],
        index=0,
        help="Select the Gemini model to generate responses."
    )
    
    # Map model label to API name and store in session state
    model_mapping = {
        "Gemini 3.1 Flash Lite": "models/gemini-3.1-flash-lite",
        "Gemini 2.5 Flash Lite": "models/gemini-2.5-flash-lite"
    }
    st.session_state.qa_model_override = model_mapping[selected_model_label]
    
    # Rate Limiting UI
    remaining_reqs = get_remaining_requests()
    st.markdown(
        f'<div class="sidebar-card">'
        f'<div class="sidebar-title">⏱️ Session Rate Limit</div>'
        f'<div class="metric-value">{remaining_reqs} <span style="font-size:1rem; font-weight:400; color:#6c757d;">/ {config.RATE_LIMIT_MAX_REQUESTS} left</span></div>'
        f'<p style="font-size:0.8rem; color:#6c757d; margin-top:0.25rem;">Resets hourly</p>'
        f'</div>',
        unsafe_allow_html=True
    )

    # Document Upload Card
    st.markdown('<div class="sidebar-title">📂 Document Upload</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Upload PDF research papers",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader",
        help="Upload up to 10 PDF documents (Max 20MB per file)"
    )

    # File Processing logic
    if uploaded_files:
        # Build the incoming hashes dict FIRST so we know exactly how many
        # are genuinely new (not already in session state).
        temp_hashes = {}
        for uf in uploaded_files:
            fb = uf.read()
            uf.seek(0)
            temp_hashes[get_file_hash(fb)] = uf

        truly_new_count = sum(
            1 for h in temp_hashes if h not in st.session_state.processed_files
        )

        count_ok, count_msg = validate_upload_count(
            len(st.session_state.processed_files), truly_new_count
        )
        if not count_ok:
            st.error(count_msg)
        else:
            # Track hashes of incoming files to detect changes
            incoming_files_hashes = {}
            has_changes = False
            
            # Read files and compute hashes
            for uploaded_file in uploaded_files:
                file_bytes = uploaded_file.read()
                # Reset pointer
                uploaded_file.seek(0)
                file_hash = get_file_hash(file_bytes)
                incoming_files_hashes[file_hash] = {
                    "bytes": file_bytes,
                    "name": sanitize_filename(uploaded_file.name),
                    "size": uploaded_file.size,
                    "type": uploaded_file.type
                }
                
            # Check for deleted files (files present in state but not in upload list)
            deleted_hashes = [h for h in st.session_state.processed_files if h not in incoming_files_hashes]
            if deleted_hashes:
                for h in deleted_hashes:
                    del st.session_state.processed_files[h]
                has_changes = True
                
            # Check for new files to process
            for file_hash, file_info in incoming_files_hashes.items():
                if file_hash not in st.session_state.processed_files:
                    # Validate size and type
                    valid, val_msg = validate_uploaded_file(file_info["name"], file_info["size"], file_info["type"])
                    if not valid:
                        st.error(val_msg)
                        continue
                        
                    # Process file
                    with st.spinner(f"Processing {file_info['name']}..."):
                        # Check embeddings cache
                        cached_data = get_cached_embeddings(file_hash)
                        if cached_data:
                            chunks = cached_data["chunks"]
                            embeddings = cached_data["embeddings"]
                            is_cached_source = True
                        else:
                            # Parse PDF
                            pages_data = extract_text_from_pdf(file_info["bytes"], file_info["name"])
                            if not pages_data:
                                st.warning(f"Could not extract text from {file_info['name']}. File may be scanned or empty.")
                                continue
                            
                            # Chunk
                            chunks = chunk_text_by_page(pages_data)
                            if not chunks:
                                st.warning(f"No chunkable content found in {file_info['name']}.")
                                continue
                                
                            # Embed
                            try:
                                embeddings = generate_embeddings([c["text"] for c in chunks])
                                # Cache embeddings
                                save_cached_embeddings(file_hash, chunks, embeddings)
                                is_cached_source = False
                            except Exception as e:
                                st.error(f"Failed to generate embeddings for {file_info['name']}: {str(e)}")
                                continue
                                
                        # Save processed file metadata
                        st.session_state.processed_files[file_hash] = {
                            "name": file_info["name"],
                            "chunks": chunks,
                            "embeddings": embeddings,
                            "cached": is_cached_source
                        }
                        has_changes = True
            
            # Rebuild FAISS if index changed
            if has_changes:
                rebuild_retriever()
                st.rerun()

    # List processed documents
    if st.session_state.processed_files:
        st.markdown('<div class="sidebar-title" style="margin-top:1.5rem;">📚 Active Documents</div>', unsafe_allow_html=True)
        for h, f in st.session_state.processed_files.items():
            badge_class = "badge-cached" if f["cached"] else "badge-processed"
            badge_label = "Cached" if f["cached"] else "Embedded"
            st.markdown(
                f'<div class="doc-item">'
                f'<span class="doc-name" title="{f["name"]}">{f["name"]}</span>'
                f'<span class="doc-badge {badge_class}">{badge_label}</span>'
                f'</div>',
                unsafe_allow_html=True
            )
            
    # Clear Chat Button
    if st.session_state.chat_history:
        st.markdown("<hr style='margin: 1.5rem 0 1rem 0;'>", unsafe_allow_html=True)
        if st.sidebar.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

# --- MAIN WINDOW ---
# Header Banner
st.markdown(
    f'<div class="header-container">'
    f'<h1 class="header-title">🔬 Multi-PDF Research Assistant</h1>'
    f'<p class="header-subtitle">Upload research papers, compare findings, and search with semantic precision</p>'
    f'</div>',
    unsafe_allow_html=True
)

# Empty State or Chat Window
if not st.session_state.processed_files:
    st.markdown(
        f'<div class="empty-state">'
        f'<div class="empty-icon">📚</div>'
        f'<h3>Welcome to the Multi-PDF Research Assistant</h3>'
        f'<p style="color:#6c757d; max-width:600px; margin:0 auto 1.5rem auto;">'
        f'Upload up to 10 PDF documents in the sidebar. The system will chunk and index their content, '
        f'allowing you to run complex context-grounded queries, extract citations, or perform comparative analysis.'
        f'</p>'
        f'<p style="font-size:0.9rem; color:#4e4376; font-weight:600;">Get started by uploading one or more files in the left sidebar!</p>'
        f'</div>',
        unsafe_allow_html=True
    )
else:
    # Display Chat History
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
            # If sources exist and it's an assistant response, display the source viewer
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("🔍 Show Retrieved Sources", expanded=False):
                    for idx, src in enumerate(msg["sources"]):
                        st.markdown(
                            f'<div class="source-block">'
                            f'<div class="source-header">Source {idx+1}: {src["document_name"]} — Page {src["page_number"]} (Similarity: {src.get("score", 0.0):.4f})</div>'
                            f'<div class="source-text">"{src["text"]}"</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )

    # Chat input
    if user_query := st.chat_input("Ask a question across the uploaded documents (e.g. Compare the methodologies of these papers...)"):
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_query)
            
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        # Check API Key Configured
        if not api_key_set:
            with st.chat_message("assistant"):
                err_msg = "Please configure your Gemini API Key in the environment or Streamlit secrets to proceed."
                st.error(err_msg)
                st.session_state.chat_history.append({"role": "assistant", "content": err_msg})
            st.stop()
            
        # Check Rate Limit
        allowed, remaining = check_rate_limit()
        if not allowed:
            with st.chat_message("assistant"):
                warning_msg = (
                    "⚠️ **Rate Limit Exceeded**\n\n"
                    "You have reached your limit of 10 questions per hour for this session. "
                    "Please wait a while before submitting more queries."
                )
                st.markdown(warning_msg)
                st.session_state.chat_history.append({"role": "assistant", "content": warning_msg})
            st.stop()

        # Display loading indicator
        with st.chat_message("assistant"):
            with st.spinner("Analyzing context & generating response..."):
                active_hashes = list(st.session_state.processed_files.keys())
                
                # Check Question Cache
                cached_qa = get_cached_answer(user_query, active_hashes)
                if cached_qa:
                    ans, retrieved_sources = cached_qa
                    # To visual feedback, let user know it was retrieved from cache
                    st.caption("⚡ Retrieved from Cache")
                else:
                    # Retrieve context
                    retrieved_sources = st.session_state.retriever.retrieve(user_query)
                    
                    # Generate Answer
                    ans = answer_question(user_query, retrieved_sources)
                    
                    # Cache the generated Q&A
                    save_cached_answer(user_query, active_hashes, ans, retrieved_sources)
                    
                    # Record API request
                    record_request()
                
                st.markdown(ans)
                
                # Render sources expander if sources found
                if retrieved_sources:
                    with st.expander("🔍 Show Retrieved Sources", expanded=False):
                        for idx, src in enumerate(retrieved_sources):
                            st.markdown(
                                f'<div class="source-block">'
                                f'<div class="source-header">Source {idx+1}: {src["document_name"]} — Page {src["page_number"]} (Similarity: {src.get("score", 0.0):.4f})</div>'
                                f'<div class="source-text">"{src["text"]}"</div>'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                            
            # Add assistant message to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": ans,
                "sources": retrieved_sources
            })
            
            # Force rate limit UI update
            st.rerun()
