import json
import os
from dotenv import load_dotenv

from openai import OpenAI
from services.prompt_service import load_prompt
import chromadb
from sentence_transformers import SentenceTransformer

embedding_model = None


def get_embedding_model():
    global embedding_model

    if embedding_model is None:
        embedding_model = SentenceTransformer(
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )

    return embedding_model

chroma = chromadb.PersistentClient(path="chroma_db")
collection = chroma.get_collection("support_docs")

client = OpenAI()

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

ROUTES = {
    "Kỹ thuật": "TECH_QUEUE",
    "Thanh toán": "BILLING_QUEUE",
    "Khiếu nại": "CARE_QUEUE",
    "Khẩn cấp": "EMERGENCY_QUEUE"
}


def ai_process(ticket, question):

    # Bắt buộc chuyển nhân viên
    if ticket["category"] in [
        "Khiếu nại",
        "Khẩn cấp"
    ]:
        return route_ticket(
            ticket,
            reason="Yêu cầu cần nhân viên hỗ trợ."
        )

    # Tìm kiếm tri thức
    docs = search_knowledge(question)

    if not docs:
        return route_ticket(
            ticket,
            reason="Không tìm thấy thông tin trong kho tri thức."
        )

    result = generate_answer(question, docs)

    if not result.get("resolved", False):
        return route_ticket(
            ticket,
            reason="AI không đủ thông tin để trả lời."
        )

    ticket["status"] = "Đã xử lý"
    ticket["resolved"] = True
    ticket["queue"] = "AI"
    ticket["answer"] = result.get("answer", "")
    sources = []

    seen = set()

    for doc in docs:

        if doc["source"] in seen:
            continue

        seen.add(doc["source"])

        sources.append({
            "title": doc["source"],
            "page": doc["page"],
            "url": doc["url"]
        })

    ticket["sources"] = sources
    ticket["escalation_reason"] = None

    return ticket


def route_ticket(ticket, reason, answer=None):

    ticket["status"] = "Chuyển nhân viên"

    ticket["queue"] = ROUTES.get(
        ticket["category"],
        "CARE_QUEUE"
    )

    ticket["resolved"] = False
    ticket["escalation_reason"] = reason
    ticket["answer"] = answer

    return ticket

def search_knowledge(question):

    model = get_embedding_model()
    query_embedding = model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    docs = []

    for doc, meta, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        docs.append({
            "content": doc,
            "source": meta["source"],
            "page": meta["page"],
            "distance": distance,
            "url": f"{BASE_URL}/docs/{meta['source']}"
        })

    return docs

def generate_answer(question, docs):

    context = "\n\n".join(
        doc["content"] for doc in docs
    )

    print("CONTEXT")
    print(context)

    system_prompt = load_prompt("generate_answer.txt")

    prompt = f"""
        Knowledge Base:
        {context}

        Customer Question:
        {question}
    """

    response = client.responses.create(
        model="gpt-4.1-mini",
        instructions=system_prompt,
        input=prompt
    )
    print(response.output_text)

    result = json.loads(response.output_text)

    return result