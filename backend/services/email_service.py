import imaplib
import email
from email.header import decode_header
import asyncio
import os
import smtplib
from datetime import datetime, timezone
import uuid

from services.rule_service import validate_request
from services.classify_service import classify
from services.ai_process_service import ai_process
from services.ticket_service import process_ticket
from database import ticket_collection
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


EMAIL = os.getenv("EMAIL_ADDRESS")
PASSWORD = os.getenv("EMAIL_PASSWORD")

def send_email(to_email, subject, content):

    msg = MIMEMultipart()

    msg["From"] = EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(content, "plain", "utf-8"))

    server = smtplib.SMTP("smtp.gmail.com", 587)

    server.starttls()

    server.login(EMAIL, PASSWORD)

    server.send_message(msg)

    server.quit()

def get_unread_emails():

    mail = imaplib.IMAP4_SSL("imap.gmail.com")

    mail.login(EMAIL, PASSWORD)

    mail.select('"Support AI"')

    _, messages = mail.search(None, "UNSEEN")

    ids = messages[0].split()

    results = []

    for mail_id in ids:

        _, msg = mail.fetch(mail_id, "(RFC822)")

        raw = msg[0][1]

        message = email.message_from_bytes(raw)

        sender = email.utils.parseaddr(message["From"])[1]

        subject = decode_header(message["Subject"])[0][0]

        if isinstance(subject, bytes):
            subject = subject.decode()

        body = ""

        if message.is_multipart():

            for part in message.walk():

                if part.get_content_type() == "text/plain":

                    body = part.get_payload(decode=True).decode(
                        errors="ignore"
                    )

                    break

        else:

            body = message.get_payload(
                decode=True
            ).decode(errors="ignore")

        results.append({

            "sender": sender,
            "subject": subject,
            "body": body

        })

    mail.logout()

    return results


def process_email(mail):

    ticket = process_ticket(

        full_name="Email User",

        email=mail["sender"],

        subject=mail["subject"],

        request_detail=mail["body"],

        check_limit=False
    )

    # Nội dung trả lời
    if ticket["status"] == "Chuyển nhân viên":

        content = f"""
            Xin chào,

            Yêu cầu của bạn đã được tiếp nhận.

            Mã ticket: {ticket['ticketId']}

            AI chưa đủ thông tin để trả lời nên yêu cầu đã được chuyển cho nhân viên hỗ trợ.

            Chúng tôi sẽ phản hồi bạn sớm nhất có thể.
        """

    else:

        content = f"""
            Xin chào,

            Mã ticket: {ticket['ticketId']}

            {ticket['answer']}

            Cảm ơn bạn đã liên hệ.
        """

    # Gửi mail
    send_email(
        mail["sender"],
        "Re: " + mail["subject"],
        content
    )

async def email_worker():

    while True:

        try:

            mails = get_unread_emails()

            for mail in mails:

                process_email(mail)

        except Exception as e:

            print(e)

        await asyncio.sleep(30)

def start_email_worker():

    asyncio.create_task(
        email_worker()
    )