from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from backend.connection import get_db
from backend.models.task_model import Task
from backend.models.user_model import User
from backend.schemas import TaskCreate, TaskUpdate, TaskOut
from backend.utils.token_manager import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

@router.get("/", response_model=list[TaskOut])
async def list_tasks(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.user_id == user.id).order_by(desc(Task.created_at)))
    return result.scalars().all()

@router.post("/", response_model=TaskOut)
async def create_task(data: TaskCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    task = Task(user_id=user.id, **data.model_dump())
    db.add(task); await db.commit(); await db.refresh(task)
    return task

@router.put("/{task_id}", response_model=TaskOut)
async def update_task(task_id: int, data: TaskUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    task = result.scalar_one_or_none()
    if not task: raise HTTPException(404, "Task not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(task,k,v)
    await db.commit(); await db.refresh(task)
    return task
