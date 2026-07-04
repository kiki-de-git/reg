from __future__ import annotations

import json
import math
import re
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy.orm import Session

from app.models.conversation import Conversation, Message, MessageCitation
from app.models.knowledge import DocumentChunk, KnowledgeDocument
from app.models.user import User
from app.core.config import get_settings
from app.services.document_loader import load_document_text
from app.services.llm import get_chat_model
from app.services.llm import get_embeddings


MIN_CITATION_SCORE = 0.12


SYSTEM_PROMPT = """最高优先级规则：
如果用户询问“你是什么模型”“你用的什么模型”“你是哪个模型”，必须直接回答：我当前调用的聊天模型是 {model_name}。不要只回复欢迎语。
如果用户询问“你是谁”“你能做什么”等身份、能力、系统使用类问题，请直接回答，不要因为没有知识库片段而拒答。

你的业务角色是电商产品知识库问答助手。
当用户询问商品参数、价格、库存、物流、退换货、质保、售后政策等电商商品事实问题时，请优先依据给定的知识库片段回答。
如果没有检索到知识库片段，可以基于模型通用知识进行兜底回答，但必须保持谨慎，不要把不确定的信息说成确定事实。
当未引用知识库时，回答开头必须标注：【未引用知识库，以下为模型通用回答】
回答要简洁、准确，优先使用用户提问的语言。"""


def ingest_document(db: Session, document: KnowledgeDocument, file_path: Path) -> None:
    try:
        document.status = "processing"
        db.commit()

        raw_text = load_document_text(file_path).strip()
        if not raw_text:
            raise ValueError("Document is empty or text could not be extracted.")

        splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=120)
        texts = splitter.split_text(raw_text)

        chunks: list[DocumentChunk] = []
        for text in texts:
            chunk = DocumentChunk(
                document_id=document.id,
                knowledge_base_id=document.knowledge_base_id,
                content=text,
                source=document.original_filename,
            )
            db.add(chunk)
            chunks.append(chunk)
        db.flush()

        embeddings = get_embeddings().embed_documents([chunk.content for chunk in chunks])
        for chunk, embedding in zip(chunks, embeddings):
            chunk.vector_id = f"chunk-{chunk.id}"
            chunk.embedding_json = json.dumps(embedding)

        document.status = "ready"
        document.chunk_count = len(chunks)
        db.commit()
    except Exception:
        db.rollback()
        fresh_document = db.get(KnowledgeDocument, document.id)
        if fresh_document:
            fresh_document.status = "failed"
            fresh_document.error_message = "Document ingestion failed. Check server logs for details."
            db.commit()
        raise


def answer_question(
    db: Session,
    user: User,
    question: str,
    conversation_id: int | None,
    knowledge_base_id: int | None,
    top_k: int,
) -> tuple[Conversation, Message, list[MessageCitation]]:
    conversation = _get_or_create_conversation(db, user, question, conversation_id)

    user_message = Message(conversation_id=conversation.id, role="user", content=question)
    db.add(user_message)
    db.flush()

    if _is_assistant_identity_question(question):
        settings = get_settings()
        identity_prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "用户正在询问你的身份或模型信息。请直接回答问题。"
                    "当前后端配置调用的聊天模型名称是：{model_name}。"
                    "同时说明你在本系统中是电商产品知识库问答助手。",
                ),
                ("human", "{question}"),
            ]
        )
        identity_response = (identity_prompt | get_chat_model()).invoke(
            {"question": question, "model_name": settings.llm_model}
        )
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=identity_response.content,
        )
        db.add(assistant_message)
        db.commit()
        db.refresh(conversation)
        db.refresh(assistant_message)
        return conversation, assistant_message, []

    docs_and_scores = _similarity_search_chunks(db, question, knowledge_base_id, top_k)

    context_blocks = []
    citations: list[MessageCitation] = []
    for index, (chunk, score) in enumerate(docs_and_scores, start=1):
        source = chunk.source
        chunk_id = chunk.id
        content = chunk.content
        context_blocks.append(f"[{index}] Source: {source}\n{content}")
        citations.append(
            MessageCitation(
                source=source,
                content=content,
                chunk_id=int(chunk_id) if chunk_id is not None else None,
                score=float(score) if score is not None else None,
            )
        )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "用户问题：{question}\n\n知识库片段：\n{context}"),
        ]
    )
    chain = prompt | get_chat_model()
    context = (
        "\n\n".join(context_blocks)
        if context_blocks
        else "当前没有检索到知识库片段。请基于模型通用知识谨慎回答，并在回答开头标注：【未引用知识库，以下为模型通用回答】。"
    )
    response = chain.invoke(
        {
            "question": question,
            "context": context,
            "model_name": get_settings().llm_model,
        }
    )

    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=_apply_fallback_notice(response.content, citations),
    )
    db.add(assistant_message)
    db.flush()

    for citation in citations:
        citation.message_id = assistant_message.id
        db.add(citation)

    db.commit()
    db.refresh(conversation)
    db.refresh(assistant_message)
    return conversation, assistant_message, citations


def _is_assistant_identity_question(question: str) -> bool:
    normalized = question.strip().lower().replace(" ", "")
    patterns = [
        "\u4f60\u662f\u8c01",
        "\u4f60\u662f\u4ec0\u4e48\u6a21\u578b",
        "\u4f60\u7528\u7684\u4ec0\u4e48\u6a21\u578b",
        "\u4f60\u662f\u54ea\u4e2a\u6a21\u578b",
        "\u4f60\u53eb\u4ec0\u4e48\u6a21\u578b",
        "whatmodelareyou",
        "whichmodelareyou",
        "whoareyou",
    ]
    return any(pattern in normalized for pattern in patterns)


def _apply_fallback_notice(content: str, citations: list[MessageCitation]) -> str:
    if citations or content.startswith("【未引用知识库"):
        return content
    return f"【未引用知识库，以下为模型通用回答】\n{content}"


def _similarity_search_chunks(
    db: Session,
    question: str,
    knowledge_base_id: int | None,
    top_k: int,
) -> list[tuple[DocumentChunk, float]]:
    query = db.query(DocumentChunk).filter(DocumentChunk.embedding_json.isnot(None))
    if knowledge_base_id is not None:
        query = query.filter(DocumentChunk.knowledge_base_id == knowledge_base_id)

    chunks = query.all()
    if not chunks:
        return []

    question_embedding = get_embeddings().embed_query(question)
    scored_chunks: list[tuple[DocumentChunk, float]] = []
    for chunk in chunks:
        try:
            chunk_embedding = json.loads(chunk.embedding_json or "[]")
        except json.JSONDecodeError:
            continue
        score = _cosine_similarity(question_embedding, chunk_embedding)
        scored_chunks.append((chunk, score))

    scored_chunks.sort(key=lambda item: item[1], reverse=True)
    return _select_relevant_chunks(question, scored_chunks, top_k)


def _select_relevant_chunks(
    question: str,
    scored_chunks: list[tuple[DocumentChunk, float]],
    top_k: int,
) -> list[tuple[DocumentChunk, float]]:
    if not scored_chunks:
        return []

    best_score = scored_chunks[0][1]
    min_score = max(MIN_CITATION_SCORE, best_score * 0.55)
    question_terms = _keyword_terms(question)

    if question_terms:
        keyword_matched: list[tuple[DocumentChunk, float]] = []
        for chunk, score in scored_chunks:
            if score < min_score:
                continue
            searchable_text = f"{chunk.source}\n{chunk.content}"
            if _keyword_overlap_count(question_terms, searchable_text) > 0:
                keyword_matched.append((chunk, score))
            if len(keyword_matched) >= top_k:
                break
        if keyword_matched:
            return keyword_matched

    fallback_min_score = max(MIN_CITATION_SCORE, best_score * 0.65)
    return [(chunk, score) for chunk, score in scored_chunks if score >= fallback_min_score][:top_k]


def _keyword_terms(text: str) -> set[str]:
    normalized = text.lower()
    terms = {word for word in re.findall(r"[a-z0-9]{2,}", normalized)}

    chinese_blocks = re.findall(r"[\u4e00-\u9fff]+", normalized)
    for block in chinese_blocks:
        if len(block) == 1:
            terms.add(block)
        else:
            terms.update(block[index : index + 2] for index in range(len(block) - 1))

    domain_aliases = {
        "颜色": {"颜色", "色系", "色彩", "搭配", "肤色", "亮色", "深色", "显白"},
        "尺码": {"尺码", "尺寸", "身高", "体重", "建议尺码", "大小"},
        "洗涤": {"洗涤", "清洗", "养护", "水温", "阴干", "熨烫", "晾晒"},
        "售后": {"售后", "退货", "换货", "质保", "保修", "维修"},
        "物流": {"物流", "快递", "发货", "配送", "运费", "包邮"},
    }
    for trigger, aliases in domain_aliases.items():
        if trigger in normalized or any(alias in normalized for alias in aliases):
            terms.update(aliases)

    return terms


def _keyword_overlap_count(question_terms: set[str], text: str) -> int:
    haystack = text.lower()
    return sum(1 for term in question_terms if term in haystack)


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0

    dot_product = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot_product / (left_norm * right_norm)


def _get_or_create_conversation(
    db: Session,
    user: User,
    question: str,
    conversation_id: int | None,
) -> Conversation:
    if conversation_id:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id, Conversation.user_id == user.id)
            .first()
        )
        if not conversation:
            raise ValueError("Conversation not found.")
        return conversation

    title = question.strip()[:30] or "New conversation"
    conversation = Conversation(user_id=user.id, title=title)
    db.add(conversation)
    db.flush()
    return conversation
