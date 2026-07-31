from datetime import datetime, timezone
from database import ticket_collection

MAX_REQUEST_PER_DAY = 100

def check_daily_limit(email: str):

    now = datetime.now(timezone.utc)

    start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    end = now.replace(
        hour=23,
        minute=59,
        second=59,
        microsecond=999999
    )

    count = ticket_collection.count_documents({
        "email": email,
        "createdAt": {
            "$gte": start,
            "$lte": end
        }
    })

    return count < MAX_REQUEST_PER_DAY