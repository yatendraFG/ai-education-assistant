# debug_backprop.py (temporary)
from rag.vector_store import get_vector_store

vs = get_vector_store()
retriever = vs.as_retriever(search_kwargs={"k": 4})

docs = retriever.invoke("What is backpropagation?")

print(f"Retrieved {len(docs)} chunks:\n")
for i, d in enumerate(docs):
    print(f"--- Chunk {i+1} ---")
    print(f"Source: {d.metadata.get('source', 'unknown')}")
    print(f"Content: {d.page_content[:300]}...")
    print()