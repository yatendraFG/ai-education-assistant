
from rag.document_loader import load_document
from rag.text_splitter import split_documents

# Load document
documents = load_document("sample.txt")

# Split document
chunks = split_documents(
    documents,
    chunk_size=100,
    chunk_overlap=20
)

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i+1}:")
    print(chunk.page_content)
    print("Metadata:", chunk.metadata)
