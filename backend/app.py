import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from services.limit_service import check_daily_limit
from services.rule_service import validate_request
from services.classify_service import classify
from services.ai_process_service import ai_process
from services.email_service import start_email_worker
from services.ticket_service import process_ticket
from api.tickets import router as ticket_router

from database import ticket_collection

# Đọc file .env
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_email_worker()
    yield

app = FastAPI(lifespan=lifespan)
app.mount(
    "/docs",
    StaticFiles(directory="documents"),
    name="documents"
)
app.include_router(ticket_router)

# Đọc FRONTEND_URL từ .env
origins = os.getenv("FRONTEND_URL", "").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SupportRequest(BaseModel):
    fullName: str
    email: str
    subject: str
    requestDetail: str

@app.get("/")
async def home():
    return {
        "message": "Support API is running"
    }

@app.post("/support")
async def support(data: SupportRequest):

    ticket = process_ticket(
        full_name=data.fullName,
        email=data.email,
        subject=data.subject,
        request_detail=data.requestDetail,
        check_limit=True
    )

    return {
        "success": True,
        "ticket": ticket
    }