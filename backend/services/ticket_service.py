import uuid

from datetime import datetime, timezone
from fastapi import HTTPException

from database import ticket_collection
from services.limit_service import check_daily_limit
from services.rule_service import validate_request
from services.classify_service import classify
from services.ai_process_service import ai_process


def process_ticket(
    full_name: str,
    email: str,
    subject: str,
    request_detail: str,
    check_limit: bool = True
):

    # Giới hạn số request/ngày (chỉ dùng cho web)
    if check_limit:
        if not check_daily_limit(email):
            raise HTTPException(
                status_code=429,
                detail={
                    "code": "LIMIT_EXCEEDED",
                    "message": "Mỗi email chỉ được gửi tối đa 100 yêu cầu mỗi ngày."
                }
            )

    # Validate
    is_valid, code, message = validate_request(
        subject,
        request_detail
    )

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_REQUEST",
                "message": message
            }
        )

    # Classify
    result = classify(
        subject,
        request_detail
    )

    # Ticket
    ticket = {
        "ticketId": f"TK-{uuid.uuid4().hex[:8].upper()}",
        "category": result["category"],
        "priority": result["priority"],

        "status": "AI_PROCESSING",

        "answer": None,
        "sources": [],

        "queue": None,
        "resolved": False,
        "escalation_reason": None
    }

    # AI
    ai_process(
        ticket,
        request_detail
    )

    # Mongo
    ticket_collection.insert_one({

        "ticketId": ticket["ticketId"],

        "fullName": full_name,
        "email": email,

        "subject": subject,
        "requestDetail": request_detail,

        "category": ticket["category"],
        "priority": ticket["priority"],

        "status": ticket["status"],
        "resolved": ticket["resolved"],

        "answer": ticket["answer"],
        "sources": ticket["sources"],

        "queue": ticket["queue"],
        "escalation_reason": ticket["escalation_reason"],

        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc)

    })

    return ticket