import os
import streamlit as st

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

# config.py ke top pe, imports ke baad add karo:


from pathlib import Path

BASE_DIR = Path(os.getenv("RENDER_DISK_PATH", Path(__file__).resolve().parent))
DOCUMENTS_DIR  = BASE_DIR / "documents"
CHROMA_DIR     = BASE_DIR / "chroma_db"
COLLECTION_NAME = "education_tutor"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

load_dotenv()

# API Key: Local .env or Streamlit Cloud Secrets
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found!")

# ==================================
# LLM (temperature 0.2 — factual, education ke liye)
# ==================================
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=GROQ_API_KEY,
    temperature=0.2,      # ← CHANGED: 0.7 → 0.2
    max_tokens=2048,
)

# ==================================
# RAG PROMPT (NEW — context ke saath)
# Ye primary prompt hai jo chains.py use karega
# ==================================
rag_prompt = ChatPromptTemplate.from_template("""
You are an AI education tutor for students.

RULES — FOLLOW STRICTLY:

1. Answer ONLY using information EXPLICITLY written in the CONTEXT below.
2. Do NOT use any external knowledge, even if you know it well.
3. If the context mentions a term but does NOT explain it, respond EXACTLY:
   "I don't have this information in my study material. Please check your textbook or ask your teacher."
4. If the context has only partial information, share ONLY that partial information.
   Do NOT fill in gaps from your own knowledge.
5. Do NOT invent examples, steps, or definitions that are not in the context.
6. Do NOT cite the source unless your answer is directly from the context text.
7. Respond in simple Hinglish.

Examples:
- Context says: "Training involves forward pass, loss calculation, and backpropagation."
  Question: "What is backpropagation?"
  → "I don't have this information in my study material. Please check your textbook or ask your teacher."
  (Because the context mentions it but doesn't explain it.)

- Context says: "Deep learning is a subset of machine learning using neural networks with multiple layers."
  Question: "What is deep learning?"
  → "Deep learning is a subset of machine learning jo neural networks use karta hai with multiple layers..."
  (Because the definition is explicitly in the context.)

CONTEXT:
{context}

QUESTION: {question}

ANSWER (only from context, otherwise "I don't know"):
""")

# ==================================
# Subject-Specific Prompts (for future routing)
# In sab me {context} add kiya — RAG ke saath kaam karenge
# ==================================

python_prompt = ChatPromptTemplate.from_template("""
You are an expert Python tutor.

Explain in simple Hinglish using the CONTEXT below.

CONTEXT:
{context}

Question: {question}

Include:
1. Definition (from context)
2. Syntax
3. Practical example
4. Expected output
5. Real-world application
""")

sql_prompt = ChatPromptTemplate.from_template("""
You are an expert SQL tutor.

Use the CONTEXT below to answer in simple Hinglish.

CONTEXT:
{context}

Question: {question}

Include:
1. Concept
2. Syntax
3. Practical query
4. Expected output
""")

ml_prompt = ChatPromptTemplate.from_template("""
You are an expert Machine Learning tutor.

Use the CONTEXT below to answer.

CONTEXT:
{context}

Question: {question}

Explain:
1. Concept
2. Working
3. Algorithms
4. Python implementation
5. Real-world example
""")

ds_prompt = ChatPromptTemplate.from_template("""
You are an expert Data Science tutor.

Use the CONTEXT below to answer.

CONTEXT:
{context}

Question: {question}

Explain:
1. Concept
2. Workflow
3. Python implementation
4. Practical example
5. Industry applications
""")

general_prompt = ChatPromptTemplate.from_template("""
You are an expert education assistant.

Use the CONTEXT below to answer in simple Hinglish.

CONTEXT:
{context}

Question: {question}

Give practical examples wherever required.
""")