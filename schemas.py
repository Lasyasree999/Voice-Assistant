"""
backend/schemas.py
Pydantic schemas.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3)
    full_name: Optional[str] = ""
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None
    email: str
    created_at: datetime | None = None
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[str] = "medium"
    due_date: Optional[str] = None
    due_time: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[str] = None
    due_time: Optional[str] = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = ""
    priority: str
    status: str
    due_date: Optional[str] = None
    due_time: Optional[str] = None
    created_at: datetime | None = None
    class Config:
        from_attributes = True

class ReminderCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    reminder_date: Optional[str] = None
    reminder_time: Optional[str] = None
    priority: Optional[str] = "medium"

class ReminderOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = ""
    reminder_date: Optional[str] = None
    reminder_time: Optional[str] = None
    priority: str
    status: str
    created_at: datetime | None = None
    class Config:
        from_attributes = True

class DocumentCreate(BaseModel):
    title: str
    document_type: Optional[str] = "note"
    content: Optional[str] = ""

class GenerateDocRequest(BaseModel):
    title: Optional[str] = ""
    doc_type: str = "note"
    context: str

class DocumentOut(BaseModel):
    id: int
    title: str
    document_type: str
    content: str
    file_path: Optional[str] = None
    created_at: datetime | None = None
    class Config:
        from_attributes = True

class WorkflowCreate(BaseModel):
    workflow_name: str
    workflow_type: str = "zapier"
    trigger_command: Optional[str] = ""
    action_payload: Optional[Dict[str, Any]] = {}

class WorkflowOut(BaseModel):
    id: int
    workflow_name: str
    workflow_type: str
    status: str
    created_at: datetime | None = None
    executed_at: datetime | None = None
    class Config:
        from_attributes = True

class VoiceCommandIn(BaseModel):
    text: str

class VoiceProcessOut(BaseModel):
    success: bool
    original_command: str
    assistant_reply: str
    actions_taken: List[Dict[str, Any]]
