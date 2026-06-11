from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from backend.database import Base

class VoiceHistory(Base):
    __tablename__ = "voice_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    raw_text = Column(Text, nullable=False)
    detected_intent = Column(String(80), default="general")
    entities = Column(Text, default="{}")
    actions_taken = Column(Text, default="[]")
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
