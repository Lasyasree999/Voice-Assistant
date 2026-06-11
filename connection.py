"""
backend/connection.py
Async SQLAlchemy engine, DB session, and table initialization.
"""
import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from backend.database import Base

# Import models so Base.metadata knows all tables
from backend.models.user_model import User
from backend.models.task_model import Task
from backend.models.reminder_model import Reminder
from backend.models.document_model import Document
from backend.models.workflow_model import Workflow
from backend.models.analytics_model import Analytics
from backend.models.voice_history_model import VoiceHistory

load_dotenv("backend/.env")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./backend/database/assistant.db")

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
