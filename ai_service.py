"""
Groq-based AI service for intent parsing and content generation.
"""
import os, json, re
from dotenv import load_dotenv

load_dotenv("backend/.env")

try:
    from groq import Groq
except Exception:
    Groq = None

class AIService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.client = Groq(api_key=self.api_key) if Groq and self.api_key else None

    def _fallback(self, text: str):
        lower = text.lower()
        intents = []
        if "remind" in lower or "reminder" in lower:
            intents.append({"type":"reminder","title":text[:80],"description":text,"priority":"medium","entities":self._simple_entities(text)})
        if "email" in lower or "mail" in lower or "draft" in lower:
            intents.append({"type":"email","title":"Email Draft","description":text,"priority":"medium","entities":self._simple_entities(text)})
        if "note" in lower or "notes" in lower:
            intents.append({"type":"note","title":"Voice Note","description":text,"priority":"medium","entities":{}})
        if "report" in lower:
            intents.append({"type":"report","title":"Generated Report","description":text,"priority":"medium","entities":{}})
        if not intents:
            priority = "high" if "high" in lower else "medium"
            intents.append({"type":"task","title":text[:80],"description":text,"priority":priority,"entities":{}})
        return {"intent": intents[0]["type"], "intents": intents, "entities": intents[0].get("entities", {}), "ai_reply": "Done. I processed your command.", "confidence": 0.75}

    def _simple_entities(self, text: str):
        lower = text.lower()
        entities = {}
        m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)", lower)
        if m:
            entities["time"] = m.group(0)
        if "today" in lower:
            entities["date"] = "today"
        if "tomorrow" in lower:
            entities["date"] = "tomorrow"
        if "manager" in lower:
            entities["recipient"] = "manager@example.com"
        return entities

    def analyze_intent(self, text: str):
        if not self.client:
            return self._fallback(text)

        prompt = f"""
Return ONLY valid JSON for this voice command.
Support multiple actions in one sentence.
Schema:
{{
  "intent":"task|reminder|email|note|report|summary|workflow|general",
  "intents":[
    {{"type":"task|reminder|email|note|report|summary|workflow","title":"","description":"","priority":"low|medium|high","entities":{{"date":"","time":"","recipient":"","doc_type":""}}}}
  ],
  "entities":{{}},
  "ai_reply":"",
  "confidence":0.9
}}
Command: {text}
"""
        try:
            res = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role":"user","content":prompt}],
                temperature=0.2,
                max_tokens=800
            )
            raw = res.choices[0].message.content.strip()
            raw = raw.replace("```json", "").replace("```", "").strip()
            return json.loads(raw)
        except Exception:
            return self._fallback(text)

    def generate_text(self, prompt: str, purpose: str = "document"):
        if not self.client:
            return f"{purpose.title()} Draft\n\n{prompt}\n\nGenerated using local fallback."
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role":"system","content":f"You generate professional {purpose} content."},{"role":"user","content":prompt}],
            temperature=0.5,
            max_tokens=1200
        )
        return res.choices[0].message.content.strip()

    def generate_document(self, doc_type: str, context: str, title: str = "Document"):
        return self.generate_text(f"Title: {title}\nType: {doc_type}\nContext: {context}", doc_type)

    def generate_email(self, recipient: str, topic: str, tone: str = "professional"):
        text = self.generate_text(f"Write a {tone} email to {recipient} about: {topic}\nReturn with Subject and Body.", "email")
        subject = "Generated Email"
        body = text
        if "Subject:" in text and "Body:" in text:
            subject = text.split("Subject:",1)[1].split("Body:",1)[0].strip()
            body = text.split("Body:",1)[1].strip()
        return {"recipient": recipient, "subject": subject, "body": body}

ai_service = AIService()
