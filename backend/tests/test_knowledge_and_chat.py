from __future__ import annotations

from app.models.conversation import Conversation, Message, MessageCitation
from app.models.knowledge import DocumentChunk
from app.services.rag import _apply_fallback_notice, _select_relevant_chunks
from tests.conftest import auth_headers


def test_admin_uploads_document_without_calling_embedding_service(client, monkeypatch):
    from app.api.routes import knowledge as knowledge_routes

    def fake_ingest_document(db, document, file_path):
        document.status = "ready"
        document.chunk_count = 1
        db.add(
            DocumentChunk(
                document_id=document.id,
                knowledge_base_id=document.knowledge_base_id,
                content="A100 headphones support active noise cancellation.",
                source=document.original_filename,
                vector_id=f"chunk-test-{document.id}",
            )
        )
        db.commit()

    monkeypatch.setattr(knowledge_routes, "ingest_document", fake_ingest_document)

    headers = auth_headers(client, "admin", "123456")
    kb_response = client.post("/api/knowledge-bases", json={"name": "Headphones"}, headers=headers)
    knowledge_base_id = kb_response.json()["id"]

    upload_response = client.post(
        f"/api/knowledge-bases/{knowledge_base_id}/documents",
        headers=headers,
        files={"file": ("a100.txt", b"A100 headphones support active noise cancellation.", "text/plain")},
    )

    assert upload_response.status_code == 200
    assert upload_response.json()["status"] == "ready"
    assert upload_response.json()["chunk_count"] == 1

    chunks_response = client.get(
        f"/api/knowledge-bases/documents/{upload_response.json()['id']}/chunks",
        headers=headers,
    )
    assert chunks_response.status_code == 200
    assert "active noise cancellation" in chunks_response.json()[0]["content"]


def test_chat_ask_returns_answer_and_citations_without_calling_llm(client, monkeypatch):
    from app.api.routes import chat as chat_routes

    def fake_answer_question(db, user, question, conversation_id, knowledge_base_id, top_k):
        conversation = Conversation(user_id=user.id, title=question[:30])
        db.add(conversation)
        db.flush()
        message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="The A100 supports active noise cancellation.",
        )
        db.add(message)
        db.flush()
        citation = MessageCitation(
            message_id=message.id,
            source="a100.txt",
            content="A100 headphones support active noise cancellation.",
            score=0.98,
            chunk_id=1,
        )
        db.add(citation)
        db.commit()
        return conversation, message, [citation]

    monkeypatch.setattr(chat_routes, "answer_question", fake_answer_question)

    client.post("/api/auth/register", json={"username": "carol", "password": "password123"})
    headers = auth_headers(client, "carol", "password123")

    response = client.post(
        "/api/chat/ask",
        json={"question": "Does A100 support ANC?", "top_k": 5},
        headers=headers,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"] == "The A100 supports active noise cancellation."
    assert payload["citations"][0]["source"] == "a100.txt"


def test_fallback_answer_is_marked_when_no_citations():
    answer = _apply_fallback_notice("This is a general model answer.", [])

    assert answer.startswith("【未引用知识库，以下为模型通用回答】")


def test_cited_answer_is_not_marked_as_fallback():
    citation = MessageCitation(
        source="a100.txt",
        content="A100 supports ANC.",
        score=0.98,
        chunk_id=1,
    )

    answer = _apply_fallback_notice("A100 supports ANC.", [citation])

    assert answer == "A100 supports ANC."


def test_relevance_filter_excludes_unrelated_clothing_chunks():
    color_chunk = DocumentChunk(
        document_id=1,
        knowledge_base_id=1,
        content="颜色搭配禁忌：避免大面积高饱和撞色，肤色偏黄时避免冷调荧光色。",
        source="颜色选择.txt",
    )
    size_chunk = DocumentChunk(
        document_id=2,
        knowledge_base_id=1,
        content="身高155-165cm，体重75-95斤，建议尺码S。",
        source="尺码推荐.txt",
    )
    care_chunk = DocumentChunk(
        document_id=3,
        knowledge_base_id=1,
        content="洗涤时水温不超过30℃，建议阴干，避免暴晒。",
        source="洗涤养护.txt",
    )

    selected = _select_relevant_chunks(
        "颜色搭配禁忌有哪些",
        [(color_chunk, 0.26), (size_chunk, 0.20), (care_chunk, 0.18)],
        top_k=5,
    )

    assert [chunk.source for chunk, _score in selected] == ["颜色选择.txt"]
