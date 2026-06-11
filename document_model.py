from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    document_type = Column(String(80), default="note")
    content = Column(Text, default="")
    file_path = Column(String(500), nullable=True)
    file_format = Column(String(20), default="txt")
    source_command = Column(Text, nullable=True)
    ai_generated = Column(String(10), default="yes")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
