from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class KnowledgeBaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class KnowledgeDocumentOut(BaseModel):
    id: int
    knowledge_base_id: int
    original_filename: str
    status: str
    error_message: str | None
    chunk_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeBaseOut(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    documents: list[KnowledgeDocumentOut] = []

    model_config = {"from_attributes": True}


class DocumentChunkOut(BaseModel):
    id: int
    document_id: int
    content: str
    source: str
    created_at: datetime

    model_config = {"from_attributes": True}
