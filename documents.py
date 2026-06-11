from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pathlib import Path
import os

from backend.connection import get_db
from backend.models.document_model import Document
from backend.models.user_model import User
from backend.schemas import DocumentOut, GenerateDocRequest
from backend.utils.token_manager import get_current_user
from backend.services.ai_service import ai_service
from backend.services.doc_service import generate_file
from backend.services.email_service import email_service

router = APIRouter(prefix="/api/documents", tags=["documents"])
email_router = APIRouter(prefix="/api/emails", tags=["emails"])

@router.get("/", response_model=list[DocumentOut])
async def list_documents(
    category: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(Document).where(Document.user_id == user.id)

    if category == "emails":
        query = query.where(Document.document_type == "email")

    elif category == "notes":
        query = query.where(Document.document_type == "note")

    elif category == "summaries":
        query = query.where(Document.document_type == "summary")

    elif category == "reports":
        query = query.where(Document.document_type == "report")

    result = await db.execute(
        query.order_by(desc(Document.created_at))
    )

    return result.scalars().all()

@router.post("/generate", response_model=DocumentOut, status_code=201)
async def generate_doc(data: GenerateDocRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    title = data.title or data.doc_type.replace("_"," ").title()
    content = ai_service.generate_document(data.doc_type, data.context, title)
    path = await generate_file(title, content, "txt", data.doc_type)
    doc = Document(user_id=user.id, title=title, document_type=data.doc_type, content=content, file_path=path)
    db.add(doc); await db.commit(); await db.refresh(doc)
    return doc

@router.get("/{doc_id}/download")
async def download_document(
    doc_id: int,
    fmt: str = "pdf",
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.user_id == user.id
        )
    )

    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    filepath = await generate_file(
        title=doc.title,
        content=doc.content,
        fmt=fmt,
        doc_type=doc.document_type
    )

    return FileResponse(
        path=filepath,
        filename=os.path.basename(filepath),
        media_type="application/pdf"
    )

@email_router.get("/")
async def list_email_drafts():
    return email_service.list_drafts()

@email_router.post("/generate")
async def generate_email_draft(recipient: str, topic: str, tone: str = "professional"):
    return email_service.create_email_draft(recipient, topic, tone)
