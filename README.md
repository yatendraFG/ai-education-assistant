# 🎓 AI Education Assistant

A powerful RAG (Retrieval-Augmented Generation) based AI tutor that answers questions strictly from your uploaded study materials.

## Features
- 📄 Upload PDF, DOCX, or TXT files
- 🧠 Powered by Groq (LLaMA 3) and HuggingFace Embeddings
- 🔒 Per-user isolated workspaces (No data leaks)
- 💬 DeepSeek-style clean UI with Chat History
- 🚫 Zero Hallucination (Answers only from documents)

## Tech Stack
Streamlit, LangChain, ChromaDB, Groq API, HuggingFace

## How to Run Locally
1. Clone the repo:
   `git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git`
2. Create virtual environment:
   `python -m venv venv`
   `.\venv\Scripts\activate`
3. Install dependencies:
   `pip install -r requirements.txt`
4. Add your Groq API Key in `.env` (refer `.env.example`)
5. Run the app:
   `streamlit run app.py`