from __future__ import annotations

from pathlib import Path
from typing import List
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user, require_admin
from app.core.config import get_settings
from app.db.session import get_db
from app.models.knowledge import DocumentChunk, KnowledgeBase, KnowledgeDocument
from app.models.user import User
from app.schemas.knowledge import DocumentChunkOut, KnowledgeBaseCreate, KnowledgeBaseOut, KnowledgeDocumentOut
from app.services.rag import ingest_document


router = APIRouter(prefix="/knowledge-bases", tags=["knowledge"])


@router.get("", response_model=List[KnowledgeBaseOut])
def list_knowledge_bases(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(KnowledgeBase)
        .options(selectinload(KnowledgeBase.documents))
        .order_by(KnowledgeBase.created_at.desc())
        .all()
    )


@router.post("", response_model=KnowledgeBaseOut)
def create_knowledge_base(
    payload: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    knowledge_base = KnowledgeBase(name=payload.name, description=payload.description, created_by=admin.id)
    db.add(knowledge_base)
    db.commit()
    db.refresh(knowledge_base)
    return knowledge_base


@router.delete("/{knowledge_base_id}")
def delete_knowledge_base(
    knowledge_base_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    knowledge_base = db.get(KnowledgeBase, knowledge_base_id)
    if not knowledge_base:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge base not found.")
    db.delete(knowledge_base)
    db.commit()
    return {"message": "Knowledge base deleted."}


@router.post("/{knowledge_base_id}/documents", response_model=KnowledgeDocumentOut)
def upload_document(
    knowledge_base_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    knowledge_base = db.get(KnowledgeBase, knowledge_base_id)
    if not knowledge_base:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge base not found.")

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".md", ".pdf", ".docx", ".csv", ".xlsx", ".xls"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type.")

    settings = get_settings()
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid4().hex}{suffix}"
    stored_path = settings.upload_path / stored_filename
    with stored_path.open("wb") as output:
        output.write(file.file.read())

    document = KnowledgeDocument(
        knowledge_base_id=knowledge_base_id,
        original_filename=file.filename or stored_filename,
        stored_filename=stored_filename,
        status="pending",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        ingest_document(db, document, stored_path)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Document processing failed: {exc}") from exc

    db.refresh(document)
    return document


@router.get("/{knowledge_base_id}/documents", response_model=List[KnowledgeDocumentOut])
def list_documents(
    knowledge_base_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return (
        db.query(KnowledgeDocument)
        .filter(KnowledgeDocument.knowledge_base_id == knowledge_base_id)
        .order_by(KnowledgeDocument.created_at.desc())
        .all()
    )


@router.get("/documents/{document_id}/chunks", response_model=List[DocumentChunkOut])
def list_document_chunks(
    document_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.id.asc())
        .all()
    )
