# rag/chains.py — full updated file

from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import llm, rag_prompt
from rag.vector_store import get_vector_store, get_session_store


def format_docs(docs):
    if not docs:
        return "No relevant context found."
    return "\n\n---\n\n".join(
        f"[Source: {d.metadata.get('source_name', d.metadata.get('source', 'unknown'))}]\n"
        f"{d.page_content}"
        for d in docs
    )


def build_rag_chain(ws_id: str | None = None):
    """
    Build the RAG chain.
    ws_id → session store (per-student), else global store (legacy).
    """
    store = get_session_store(ws_id) if ws_id else get_vector_store()

    retriever = store.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4, "fetch_k": 10},
    )

    return (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough(),
        }
        | rag_prompt
        | llm
        | StrOutputParser()
    )


if __name__ == "__main__":
    chain = build_rag_chain()
    print(chain.invoke("What is deep learning?"))