from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    priority = Column(String(30), default="medium")
    status = Column(String(30), default="pending")
    due_date = Column(String(50), nullable=True)
    due_time = Column(String(50), nullable=True)
    source_command = Column(Text, nullable=True)
    ai_generated = Column(String(10), default="yes")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
