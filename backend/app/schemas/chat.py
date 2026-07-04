from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CitationOut(BaseModel):
    source: str
    content: str
    score: float | None = None
    chunk_id: int | None = None

    model_config = {"from_attributes": True}


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime
    citations: list[CitationOut] = []

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationDetail(ConversationOut):
    messages: list[MessageOut] = []


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", max_length=120)


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    conversation_id: int | None = None
    knowledge_base_id: int | None = None
    top_k: int = Field(default=3, ge=1, le=10)


class AskResponse(BaseModel):
    conversation_id: int
    answer: str
    citations: list[CitationOut]
