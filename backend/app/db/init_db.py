from __future__ import annotations

from pathlib import Path

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import engine
from app.models.user import User


def init_db(db: Session) -> None:
    settings = get_settings()
    Path("storage").mkdir(exist_ok=True)
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    settings.chroma_path.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns()

    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        db.add(
            User(
                username="admin",
                password_hash=get_password_hash("123456"),
                role="admin",
                is_active=True,
            )
        )
        db.commit()


def _ensure_sqlite_columns() -> None:
    if not str(engine.url).startswith("sqlite"):
        return
    inspector = inspect(engine)
    if "document_chunks" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("document_chunks")}
    if "embedding_json" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE document_chunks ADD COLUMN embedding_json TEXT"))
