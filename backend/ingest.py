import os
import uuid
import re

import chromadb
from pypdf import PdfReader
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

openai_client = OpenAI()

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

CHUNK_SIZE = 500
OVERLAP = 50


def split_text(text: str):
    text = text.replace("\r", "")

    # Chuẩn hóa xuống dòng
    text = re.sub(r"\n+", "\n", text)

    # Tách theo các heading phổ biến
    sections = re.split(
        r'(?=(?:\d+\.\s|Bước\s+\d+|Trường hợp\s+\d+|Lỗi\s+".*?"|Quy trình|Thời gian|Điều kiện))',
        text,
        flags=re.IGNORECASE,
    )

    chunks = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        if len(section) <= CHUNK_SIZE:
            chunks.append(section)
            continue

        start = 0

        while start < len(section):

            end = start + CHUNK_SIZE

            chunks.append(section[start:end])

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

        document_title = (
            os.path.splitext(file_name)[0]
            .replace("_", " ")
            .replace("-", " ")
        )

        for chunk_index, chunk in enumerate(chunks):

            chunk_text = f"""
                Document: {document_title}

                Source File: {file_name}

                Content:
                {chunk}
            """

            embedding = openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=chunk_text
            ).data[0].embedding

            collection.add(
                ids=[str(uuid.uuid4())],
                embeddings=[embedding],
                documents=[chunk_text],
                metadatas=[
                    {
                        "source": file_name,
                        "page": page_index + 1,
                        "chunk": chunk_index,
                        "document": document_title
                    }
                ]
            )
print(f"Added {file_name} page {page_index + 1} chunk {chunk_index}")
print("=" * 50)
print("Collection:", COLLECTION_NAME)
print("Total documents:", collection.count())
print("Done.")