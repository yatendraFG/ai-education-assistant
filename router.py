
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config import llm

from chains import (
    python_chain,
    sql_chain,
    ml_chain,
    ds_chain,
    general_chain
)

# =========================================
# 1. Router Prompt
# =========================================

router_prompt = ChatPromptTemplate.from_template("""
You are an intelligent education question router.

Classify the user's question into exactly one category:

python
sql
ml
ds
general

Category definitions:

python:
Python programming, functions, OOP, decorators,
loops, libraries, pandas, numpy, etc.

sql:
SQL, MySQL, database, queries, joins,
subqueries, stored procedures, etc.

ml:
Machine Learning, algorithms, regression,
classification, clustering, model evaluation, etc.

ds:
Data Science, EDA, statistics, data analysis,
data visualization, data preprocessing, etc.

general:
Other educational questions.

User Question:
{question}

Return ONLY one category name.
""")

# =========================================
# 2. Router Chain
# =========================================

router_chain = router_prompt | llm | StrOutputParser()


# =========================================
# 3. Routing Function
# =========================================

def route_question(question):

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty")

    # Existing routing logic continues here

    # Identify category
    category = router_chain.invoke({
        "question": question
    }).strip().lower()

    print("Detected Category:", category)

    # Route to appropriate chain
    if category == "python":
        response = python_chain.invoke({
            "question": question
        })

    elif category == "sql":
        response = sql_chain.invoke({
            "question": question
        })

    elif category == "ml":
        response = ml_chain.invoke({
            "question": question
        })

    elif category == "ds":
        response = ds_chain.invoke({
            "question": question
        })

    else:
        response = general_chain.invoke({
            "question": question
        })

    return response.content


# =========================================
# 4. Testing
# =========================================

if __name__ == "__main__":

    question = "Explain Python decorators with example"

    answer = route_question(question)

    print("\n========== AI EDUCATION ASSISTANT ==========\n")
    print(answer)
