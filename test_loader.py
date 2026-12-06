
from rag.document_loader import load_document

documents = load_document("sample.txt")

print("Total pages/documents:", len(documents))

for doc in documents:
    print("Content:", doc.page_content[:300])
    print("Metadata:", doc.metadata)
