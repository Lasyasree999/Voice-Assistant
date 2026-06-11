from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from backend.database import Base

class Reminder(Base):
    __tablename__ = "reminders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    reminder_date = Column(String(50), nullable=True)
    reminder_time = Column(String(50), nullable=True)
    priority = Column(String(30), default="medium")
    status = Column(String(30), default="pending")
    alarm_triggered = Column(Boolean, default=False)
    source_command = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
