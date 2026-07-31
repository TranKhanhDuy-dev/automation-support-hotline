from pathlib import Path
import os

import chromadb
from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

client = OpenAI()

CHROMA_PATH = BASE_DIR / "chroma_db"

collection = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
).get_collection("support_docs")

questions = [
    "Tôi quên mật khẩu",
    "Làm sao lấy lại mật khẩu?",
    "Không nhận được OTP",

    "Tôi không đăng nhập được",
    "Tài khoản bị khóa",
    "Website báo lỗi mạng",

    "Tôi muốn hoàn tiền",
    "Bao lâu nhận được tiền hoàn?",
    "Hoàn tiền cho đơn hàng",

    "Cách cài Windows"
]

for question in questions:

    print("=" * 100)
    print("QUESTION:", question)

    embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    ).data[0].embedding

    result = collection.query(
        query_embeddings=[embedding],
        n_results=3
    )

    docs = result["documents"][0]
    metas = result["metadatas"][0]
    distances = result["distances"][0]

    for i, (doc, meta, distance) in enumerate(zip(docs, metas, distances), start=1):

        print(f"\nTop {i}")
        print(f"Distance : {distance:.4f}")
        print(f"Source   : {meta['source']}")
        print(f"Page     : {meta['page']}")
        print(f"Chunk    : {meta['chunk']}")
        print("-" * 50)
        print(doc[:400])