import os
import uuid

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# ---------- CONFIG ----------

DOCUMENT_FOLDER = "documents"
CHROMA_FOLDER = "chroma_db"

COLLECTION_NAME = "support_docs"

# ---------- CHROMA ----------

client = chromadb.PersistentClient(path=CHROMA_FOLDER)

try:
    client.delete_collection("support_docs")
except:
    pass

collection = client.create_collection(
    name="support_docs"
)

# ---------- EMBEDDING MODEL ----------

embedding_model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# ---------- CHUNK ----------

CHUNK_SIZE = 500
OVERLAP = 50


def split_text(text):

    chunks = []

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunks.append(text[start:end])

        start += CHUNK_SIZE - OVERLAP

    return chunks


# ---------- INGEST ----------

for file_name in os.listdir(DOCUMENT_FOLDER):

    if not file_name.endswith(".pdf"):
        continue

    pdf_path = os.path.join(
        DOCUMENT_FOLDER,
        file_name
    )

    print(f"Processing {file_name}")

    reader = PdfReader(pdf_path)

    for page_index, page in enumerate(reader.pages):

        text = page.extract_text()

        if not text:
            continue

        chunks = split_text(text)

        for chunk_index, chunk in enumerate(chunks):

            embedding = embedding_model.encode(chunk).tolist()

            collection.add(

                ids=[str(uuid.uuid4())],

                embeddings=[embedding],

                documents=[chunk],

                metadatas=[
                    {
                        "source": file_name,
                        "page": page_index + 1,
                        "chunk": chunk_index
                    }
                ]
            )
print(f"Added {file_name} page {page_index + 1} chunk {chunk_index}")
print("=" * 50)
print("Collection:", COLLECTION_NAME)
print("Total documents:", collection.count())
print("Done.")