from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
import json
from datetime import datetime

from backend.connection import get_db
from backend.models.workflow_model import Workflow
from backend.models.user_model import User
from backend.schemas import WorkflowCreate, WorkflowOut
from backend.utils.token_manager import get_current_user
from backend.services.zapier_service import zapier_service

router = APIRouter(prefix="/api/workflows", tags=["workflows"])

@router.get("/", response_model=list[WorkflowOut])
async def list_workflows(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).where(Workflow.user_id == user.id).order_by(desc(Workflow.created_at)))
    return result.scalars().all()

@router.post("/", response_model=WorkflowOut)
async def create_workflow(data: WorkflowCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    wf = Workflow(user_id=user.id, workflow_name=data.workflow_name, workflow_type=data.workflow_type, trigger_command=data.trigger_command, action_payload=json.dumps(data.action_payload or {}))
    db.add(wf); await db.commit(); await db.refresh(wf)
    return wf

@router.post("/{wid}/execute")
async def execute_workflow(wid: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).where(Workflow.id == wid, Workflow.user_id == user.id))
    wf = result.scalar_one_or_none()
    if not wf: raise HTTPException(404, "Workflow not found")
    response = zapier_service.trigger_webhook({"workflow_name": wf.workflow_name, "payload": wf.action_payload})
    wf.status = "completed" if response.get("status") in ["success","skipped"] else "failed"
    wf.response_message = json.dumps(response)
    wf.executed_at = datetime.utcnow()
    await db.commit(); await db.refresh(wf)
    return {"workflow": wf, "response": response}
