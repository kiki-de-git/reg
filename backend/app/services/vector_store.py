from __future__ import annotations

from chromadb.config import Settings
from langchain_chroma import Chroma

from app.core.config import get_settings
from app.services.llm import get_embeddings


COLLECTION_NAME = "ecommerce_product_knowledge"


def get_vector_store() -> Chroma:
    settings = get_settings()
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(settings.chroma_path),
        embedding_function=get_embeddings(),
        client_settings=Settings(anonymized_telemetry=False),
    )
