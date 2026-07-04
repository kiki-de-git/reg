from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


TEST_STORAGE = Path(__file__).resolve().parent / "_storage"
TEST_STORAGE.mkdir(exist_ok=True)

os.environ["APP_ENV"] = "test"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_STORAGE / 'test_app.db'}"
os.environ["UPLOAD_DIR"] = str(TEST_STORAGE / "uploads")
os.environ["CHROMA_PERSIST_DIR"] = str(TEST_STORAGE / "chroma")
os.environ["DASHSCOPE_API_KEY"] = "test-key"
os.environ["CORS_ORIGINS"] = "http://localhost:5173,http://127.0.0.1:5173"

from app.db.base import Base
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def auth_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
