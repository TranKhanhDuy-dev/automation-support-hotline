from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database import ticket_collection
router = APIRouter(prefix="", tags=["Tickets"])

class ResolveRequest(BaseModel):
    answer: str
# ===================================================
# GET /tickets
# ===================================================
@router.get("/tickets")
def get_tickets():

    tickets = list(
        ticket_collection.find(
            {},
            {
                "_id": 0
            }
        ).sort("updatedAt", -1)
    )

    return {
        "success": True,
        "tickets": tickets
    }


# ===================================================
# GET /ticket/{ticketId}
# ===================================================
@router.get("/ticket/{ticketId}")
def get_ticket(ticketId: str):

    ticket = ticket_collection.find_one(
        {
            "ticketId": ticketId
        },
        {
            "_id": 0
        }
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "success": True,
        "ticket": ticket
    }


# ===================================================
# PUT /ticket/{ticketId}
# ===================================================
@router.put("/ticket/{ticketId}")
def resolve_ticket(ticketId: str, request: ResolveRequest):

    result = ticket_collection.update_one(
        {
            "ticketId": ticketId
        },
        {
            "$set": {
                "answer": request.answer,
                "status": "RESOLVED",
                "resolved": True,
                "updatedAt": datetime.now(timezone.utc),
                "resolvedAt": datetime.now(timezone.utc)
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    ticket = ticket_collection.find_one(
        {"ticketId": ticketId},
        {"_id": 0}
    )

    return {
        "success": True,
        "message": "Cập nhật thành công.",
        "ticket": ticket
    }