
import os
import streamlit as st

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

load_dotenv()

# API Key: Local .env or Streamlit Cloud Secrets
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found!")

# Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=GROQ_API_KEY,
    temperature=0.7,
    max_tokens=2048
)

# ==================================
# Python Prompt
# ==================================

python_prompt = ChatPromptTemplate.from_template("""
You are an expert Python tutor.

Explain in simple Hinglish.

Question: {question}

Include:
1. Definition
2. Syntax
3. Practical example
4. Expected output
5. Real-world application
""")

# ==================================
# SQL Prompt
# ==================================

sql_prompt = ChatPromptTemplate.from_template("""
You are an expert SQL tutor.

Question: {question}

Explain in simple Hinglish with:
1. Concept
2. Syntax
3. Practical query
4. Expected output
""")

# ==================================
# Machine Learning Prompt
# ==================================

ml_prompt = ChatPromptTemplate.from_template("""
You are an expert Machine Learning tutor.

Question: {question}

Explain:
1. Concept
2. Working
3. Algorithms
4. Python implementation
5. Real-world example
""")

# ==================================
# Data Science Prompt
# ==================================

ds_prompt = ChatPromptTemplate.from_template("""
You are an expert Data Science tutor.

Question: {question}

Explain:
1. Concept
2. Workflow
3. Python implementation
4. Practical example
5. Industry applications
""")

# ==================================
# General Education Prompt
# ==================================

general_prompt = ChatPromptTemplate.from_template("""
You are an expert education assistant.

Explain the question in simple Hinglish.

Question: {question}

Give practical examples wherever required.
""")
