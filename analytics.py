from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from datetime import datetime, timedelta

from backend.connection import get_db
from backend.models.user_model import User
from backend.models.task_model import Task
from backend.models.reminder_model import Reminder
from backend.models.document_model import Document
from backend.models.workflow_model import Workflow
from backend.models.voice_history_model import VoiceHistory
from backend.utils.token_manager import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/dashboard")
async def dashboard(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    tasks = (await db.execute(select(Task).where(Task.user_id == user.id))).scalars().all()
    total_tasks = len(tasks)
    completed = sum(1 for t in tasks if t.status == "completed")
    pending = sum(1 for t in tasks if t.status == "pending")
    docs = (await db.execute(select(func.count(Document.id)).where(Document.user_id == user.id))).scalar() or 0
    reminders = (await db.execute(select(func.count(Reminder.id)).where(Reminder.user_id == user.id, Reminder.status == "pending"))).scalar() or 0
    workflows = (await db.execute(select(func.count(Workflow.id)).where(Workflow.user_id == user.id))).scalar() or 0
    commands = (await db.execute(select(VoiceHistory).where(VoiceHistory.user_id == user.id).order_by(desc(VoiceHistory.created_at)).limit(10))).scalars().all()
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "pending_reminders": reminders,
        "total_documents": docs,
        "total_workflows": workflows,
        "total_voice_commands": len(commands),
        "productivity_score": min(100, completed * 20 + docs * 5 + workflows * 5),
        "recent_commands": [{"text": c.raw_text, "intent": c.detected_intent, "time": c.created_at.isoformat() if c.created_at else None} for c in commands],
        "task_breakdown": {"pending": pending, "completed": completed},
        "daily_activity": [],
        "user": {"id": user.id, "full_name": user.full_name, "email": user.email}
    }
