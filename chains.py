
from config import (
    llm,
    python_prompt,
    sql_prompt,
    ml_prompt,
    ds_prompt,
    general_prompt
)

# ==================================
# 1. Python Chain
# ==================================

python_chain = python_prompt | llm


# ==================================
# 2. SQL Chain
# ==================================

sql_chain = sql_prompt | llm


# ==================================
# 3. Machine Learning Chain
# ==================================

ml_chain = ml_prompt | llm


# ==================================
# 4. Data Science Chain
# ==================================

ds_chain = ds_prompt | llm


# ==================================
# 5. General Education Chain
# ==================================

general_chain = general_prompt | llm


# ==================================
# 6. Test Individual Chains
# ==================================

if __name__ == "__main__":

    question = "What is Python function?"

    response = python_chain.invoke({
        "question": question
    })

    print("\n========== PYTHON RESPONSE ==========\n")
    print(response.content)
