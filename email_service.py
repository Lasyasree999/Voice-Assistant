import os, smtplib, uuid
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from backend.services.ai_service import ai_service

class EmailService:
    def __init__(self):
        self.drafts = []
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")

    def create_email_draft(self, recipient, topic, tone="professional"):
        generated = ai_service.generate_email(recipient, topic, tone)
        draft = {"id": str(uuid.uuid4()), "recipient": recipient, "subject": generated["subject"], "body": generated["body"], "status": "draft", "created_at": datetime.now().isoformat()}
        self.drafts.append(draft)
        return draft

    def list_drafts(self):
        return self.drafts

email_service = EmailService()
