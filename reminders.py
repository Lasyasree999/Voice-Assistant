from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from backend.connection import get_db
from backend.models.reminder_model import Reminder
from backend.models.user_model import User
from backend.schemas import ReminderCreate, ReminderOut
from backend.utils.token_manager import get_current_user


router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.get("/", response_model=list[ReminderOut])
async def list_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Reminder)
        .where(Reminder.user_id == user.id)
        .order_by(desc(Reminder.created_at))
    )

    return result.scalars().all()


@router.post("/", response_model=ReminderOut, status_code=201)
async def create_reminder(
    data: ReminderCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    reminder = Reminder(
        user_id=user.id,
        title=data.title,
        description=data.description or "",
        reminder_date=data.reminder_date or "today",
        reminder_time=data.reminder_time or "",
        priority=data.priority or "medium",
        status="pending"
    )

    db.add(reminder)

    await db.commit()
    await db.refresh(reminder)

    return reminder


@router.get("/due")
async def due_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Reminder).where(
            Reminder.user_id == user.id,
            Reminder.status == "pending"
        )
    )

    return result.scalars().all()


@router.put("/{reminder_id}/triggered")
async def mark_reminder_triggered(
    reminder_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Reminder).where(
            Reminder.id == reminder_id,
            Reminder.user_id == user.id
        )
    )

    reminder = result.scalar_one_or_none()

    if not reminder:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found"
        )

    reminder.status = "triggered"

    await db.commit()
    await db.refresh(reminder)

    return {
        "success": True,
        "id": reminder.id,
        "status": reminder.status
    }