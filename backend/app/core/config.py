from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Ecommerce RAG Knowledge Base"
    app_env: str = "development"
    secret_key: str = "change-this-secret-in-production"
    access_token_expire_minutes: int = 60 * 24

    database_url: str = "sqlite:///./storage/app.db"
    chroma_persist_dir: str = "./storage/chroma"
    upload_dir: str = "./storage/uploads"

    dashscope_api_key: Optional[str] = None
    openai_compatible_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_base_url: Optional[str] = None
    embedding_base_url: Optional[str] = None
    llm_model: str = "qwen-plus"
    llm_enable_thinking: bool = False
    embedding_model: str = "text-embedding-v4"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def upload_path(self) -> Path:
        return Path(self.upload_dir)

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_persist_dir)

    @property
    def resolved_llm_base_url(self) -> str:
        return self.llm_base_url or self.openai_compatible_base_url

    @property
    def resolved_embedding_base_url(self) -> str:
        return self.embedding_base_url or self.openai_compatible_base_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
