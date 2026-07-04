from __future__ import annotations

from functools import lru_cache

from fastapi import HTTPException, status
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.core.config import get_settings


def _require_api_key() -> str:
    settings = get_settings()
    if not settings.dashscope_api_key or settings.dashscope_api_key.startswith("replace-"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Please configure DASHSCOPE_API_KEY in backend/.env first.",
        )
    return settings.dashscope_api_key


@lru_cache
def get_embeddings() -> OpenAIEmbeddings:
    settings = get_settings()
    return OpenAIEmbeddings(
        api_key=_require_api_key(),
        base_url=settings.resolved_embedding_base_url,
        model=settings.embedding_model,
        check_embedding_ctx_length=False,
        tiktoken_enabled=False,
    )


@lru_cache
def get_chat_model() -> ChatOpenAI:
    settings = get_settings()
    extra_body = {"enable_thinking": True} if settings.llm_enable_thinking else None
    return ChatOpenAI(
        api_key=_require_api_key(),
        base_url=settings.resolved_llm_base_url,
        model=settings.llm_model,
        temperature=0.2,
        streaming=False,
        extra_body=extra_body,
    )
