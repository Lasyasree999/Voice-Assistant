import os, requests
from datetime import datetime

class ZapierService:
    def __init__(self):
        self.webhook_url = os.getenv("ZAPIER_WEBHOOK_URL")

    def trigger_webhook(self, payload):
        if not self.webhook_url:
            return {"status": "skipped", "message": "ZAPIER_WEBHOOK_URL not configured", "payload": payload}
        r = requests.post(self.webhook_url, json={**payload, "triggered_at": datetime.now().isoformat()}, timeout=15)
        return {"status": "success" if r.ok else "failed", "status_code": r.status_code, "response": r.text}
zapier_service = ZapierService()
