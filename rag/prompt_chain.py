# rag/chains.py
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import llm
from rag.vector_store import get_vector_store


# ---------- RAG Prompt (single, unified) ----------
RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an AI education tutor for students.

Rules:
1. Answer ONLY from the provided context.
2. If the answer is not in the context, say: "I don't have information about this in my study material."
3. Explain simply, with examples.
4. Mention the source when possible.

Context:
{context}
"""),
    ("human", "{question}"),
])


def format_docs(docs):
    """Chunks + citations ko ek string me combine karo."""
    return "\n\n".join(
        f"[Source: {d.metadata.get('source_name', 'unknown')}]\n{d.page_content}"
        for d in docs
    )


def build_rag_chain():
    """Build the RAG chain — retrieve + answer."""
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )
    return chain


# ---------- Test ----------
if __name__ == "__main__":
    chain = build_rag_chain()
    question = "What is deep learning?"
    answer = chain.invoke(question)
    print("\n========== RAG RESPONSE ==========\n")
    print(answer)