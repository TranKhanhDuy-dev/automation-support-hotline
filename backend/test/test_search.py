from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_PATH = BASE_DIR / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_collection("support_docs")

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)
questions = [
    # Mật khẩu
    "Tôi quên mật khẩu",
    "Làm thế nào để đặt lại mật khẩu?",
    "Tôi không thể đăng nhập vì quên mật khẩu",

    # Đăng nhập
    "Tôi không thể đăng nhập",
    "Đăng nhập thất bại",
    "Tài khoản của tôi bị khóa",

    # Hoàn tiền
    "Tôi muốn được hoàn tiền",
    "Quá trình hoàn tiền mất bao lâu?",
    "Hoàn tiền cho đơn hàng của tôi",

    # Ngoài phạm vi hỗ trợ
    "Cách cài đặt Windows?",
    "Đặt vé máy bay",
    "Thời tiết hôm nay thế nào?"
]

for question in questions:

    print("=" * 100)
    print("Question:", question)

    embedding = model.encode(question).tolist()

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