# Multi-PDF Research Assistant

A production-ready, highly optimized Multi-PDF Research Assistant built with Python, Streamlit, FAISS, and Gemini 2.5 Flash.

## Core Features
- **Multi-PDF Upload**: Process up to 10 PDFs (max 20 MB each) with validation.
- **Robust Text Extraction**: Context-aware PDF parser tracking document names and page numbers.
- **Local FAISS Vector Database**: Fast index query processing.
- **Cost-Optimized Embedding Caching**: Local file hashing prevents duplicate API calls for previously analyzed documents.
- **Gemini 2.5 Flash Integration**: Rapid question answering using retrieved context, with citation support in the format `[Document.pdf, Page X]`.
- **Comparison Query Support**: Specialized context extraction for comparing conclusions, methodologies, or findings.
- **Premium UX Design**: Dynamic interface using modern styling, structured sidebars, remaining request counts, and expandable source viewers.
- **Secure Handling**: No exposure of API keys, sanitized filenames, and prompt injection mitigation.

---

## Installation & Setup

1. **Clone the repository** (or navigate to the project root directory).
2. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key
   ```

---

## Running Locally

To launch the web application, execute:
```bash
streamlit run app/main.py
```
This will open the application in your default web browser (usually at `http://localhost:8501`).

---

## Deployment to Streamlit Cloud

1. **Push your code** to a public GitHub repository. Make sure to include:
   - `app/` folder
   - `requirements.txt`
   - `.gitignore` (excluding `.env`, `app_cache/`, `__pycache__/`)
2. **Deploy via Streamlit**:
   - Go to [Streamlit Share](https://share.streamlit.io/) and log in.
   - Click **New app**, select your Repository, Branch, and Main file path (set main file to `app/main.py`).
3. **Add Secrets**:
   - Before launching, open **Advanced settings**.
   - In the **Secrets** section, add your Gemini API key:
     ```toml
     GEMINI_API_KEY = "your_actual_gemini_api_key"
     ```
   - Click **Deploy**.
