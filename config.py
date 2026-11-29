
import os
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=GROQ_API_KEY,
    temperature=0.7
)

# Python Prompt
python_prompt = ChatPromptTemplate.from_template("""
You are an expert Python programming tutor.

Explain in simple Hinglish.

Question: {question}

Include:
1. Definition
2. Syntax
3. Practical example
4. Output
5. Real-world application
""")

# SQL Prompt
sql_prompt = ChatPromptTemplate.from_template("""
You are an expert SQL tutor.

Question: {question}

Include:
1. Concept
2. SQL syntax
3. Practical query
4. Expected output
""")

# Machine Learning Prompt
ml_prompt = ChatPromptTemplate.from_template("""
You are an expert Machine Learning tutor.

Question: {question}

Explain:
1. Concept
2. Working
3. Types or algorithms
4. Python implementation
5. Real-world example
""")

# Data Science Prompt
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

# General Education Prompt
general_prompt = ChatPromptTemplate.from_template("""
You are an expert education assistant.

Explain the following question in simple Hinglish.

Question: {question}

Give examples wherever required.
""")
