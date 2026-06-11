import json, os, re
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from backend.connection import get_db
from backend.models.user_model import User
from backend.models.task_model import Task
from backend.models.reminder_model import Reminder
from backend.models.document_model import Document
from backend.models.workflow_model import Workflow
from backend.models.voice_history_model import VoiceHistory
from backend.utils.token_manager import get_current_user
from backend.services.ai_service import ai_service
from backend.services.doc_service import generate_file
from backend.services.email_service import email_service
from backend.services.zapier_service import zapier_service

router = APIRouter(prefix="/api/voice", tags=["voice"])

def parse_time(text_time: str):
    if not text_time:
        return None
    return text_time

@router.post("/process")
async def process_voice_command(data: dict, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    text = (data.get("text") or "").strip()
    analysis = ai_service.analyze_intent(text)
    actions_taken = []

    intents = analysis.get("intents") or [{"type": analysis.get("intent","task"), "title": text[:80], "description": text, "priority": "medium", "entities": analysis.get("entities", {})}]

    for intent in intents:
        itype = intent.get("type","task")
        title = intent.get("title") or text[:80]
        desc = intent.get("description") or text
        priority = intent.get("priority","medium")
        entities = intent.get("entities") or {}

        if itype in ["task","general"]:
            task = Task(user_id=user.id, title=title[:200], description=desc, priority=priority, due_date=entities.get("date"), due_time=entities.get("time"), source_command=text)
            db.add(task); await db.flush()
            actions_taken.append({"type":"task_created","id":task.id,"title":task.title})

        elif itype == "reminder":
            reminder = Reminder(user_id=user.id, title=title[:200], description=desc, reminder_date=entities.get("date") or "today", reminder_time=entities.get("time"), priority=priority, source_command=text)
            db.add(reminder); await db.flush()
            actions_taken.append({"type":"reminder_created","id":reminder.id,"title":reminder.title,"time":reminder.reminder_time})

        elif itype in ["email","draft_email"]:
            recipient = entities.get("recipient") or "manager@example.com"
            draft = email_service.create_email_draft(recipient, desc)
            path = await generate_file(draft["subject"], f"To: {recipient}\nSubject: {draft['subject']}\n\n{draft['body']}", "txt", "email")
            doc = Document(user_id=user.id, title=draft["subject"], document_type="email", content=draft["body"], file_path=path, source_command=text)
            db.add(doc); await db.flush()
            actions_taken.append({"type":"email_drafted","recipient":recipient,"subject":draft["subject"],"content":draft["body"],"url":path})

        elif itype in ["note","document","report","summary","meeting_notes"]:
            doc_type = "note" if itype == "note" else itype
            content = ai_service.generate_document(doc_type, desc, title)
            path = await generate_file(title, content, "txt", doc_type)
            doc = Document(user_id=user.id, title=title, document_type=doc_type, content=content, file_path=path, source_command=text)
            db.add(doc); await db.flush()
            actions_taken.append({"type":"document_generated","id":doc.id,"title":title,"content":content,"url":path})

        elif itype in ["workflow","automation"]:
            result = zapier_service.trigger_webhook({"command": text, "intent": intent})
            wf = Workflow(user_id=user.id, workflow_name=title, workflow_type="zapier", trigger_command=text, action_payload=json.dumps(intent), status=result.get("status","completed"))
            db.add(wf); await db.flush()
            actions_taken.append({"type":"workflow_triggered","name":title,"response":result})

    hist = VoiceHistory(user_id=user.id, raw_text=text, detected_intent=analysis.get("intent","general"), entities=json.dumps(analysis.get("entities",{})), actions_taken=json.dumps(actions_taken), confidence=analysis.get("confidence",0.8))
    db.add(hist)
    await db.commit()

    return {"success": True, "original_command": text, "assistant_reply": analysis.get("ai_reply","Done!"), "actions_taken": actions_taken, "intent": analysis.get("intent","general")}

@router.post("/notes/save")
async def save_note(data: dict, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    title = data.get("title") or f"Voice Note {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    content = data.get("content") or ""
    enhanced = ai_service.generate_document("meeting_notes", content, title) if data.get("enhance") else content
    path = await generate_file(title, enhanced, "txt", "note")
    doc = Document(user_id=user.id, title=title, document_type="note", content=enhanced, file_path=path, source_command="voice_notes")
    db.add(doc); await db.commit(); await db.refresh(doc)
    return {"success": True, "id": doc.id, "title": title, "content": enhanced, "url": path}

@router.get("/history")
async def history(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(VoiceHistory).where(VoiceHistory.user_id == user.id).order_by(desc(VoiceHistory.created_at)).limit(50))
    rows = result.scalars().all()
    return [{"id": r.id, "raw_text": r.raw_text, "detected_intent": r.detected_intent, "actions_taken": json.loads(r.actions_taken or "[]"), "created_at": r.created_at.isoformat() if r.created_at else None} for r in rows]

@router.get("/status")
async def voice_status():
    return {"status": "active"}
