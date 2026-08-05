"""Chat RAG dengan streaming SSE, riwayat percakapan, dan input gambar."""

import base64
import binascii
import json
import logging
import re
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import get_settings
from app.db import get_db, get_sessionmaker
from app.models import Conversation, Message, User
from app.rag.guardrails import classify_question
from app.rag.llm import AnswerResult, stream_answer
from app.rag.prompt_builder import (
    GREETING_ANSWER,
    NOT_FOUND_ANSWER,
    OUT_OF_SCOPE_ANSWER,
    RESTRICTED_ANSWER,
    build_capability_answer,
    build_user_message,
    citations_from_hits,
)
from app.rag.retriever import retrieve
from app.rag.verified_answers import build_verified_answer

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])
_IMAGE_DATA_URL = re.compile(r"^data:(image/(?:png|jpeg|webp));base64,(.+)$", re.DOTALL)
_FOLLOW_UP = re.compile(
    r"\b(itu|tersebut|tadi|dia|mereka|dokumen itu|orang itu|bagaimana dengan|"
    r"lalu|selanjutnya|berapa jumlahnya|siapa namanya)\b",
    re.IGNORECASE,
)


class ChatRequest(BaseModel):
    question: str
    conversation_id: UUID | None = None
    image_data_url: str | None = None


@router.get("/conversations")
def list_conversations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Conversation)
        .where(Conversation.user_id == user.id)
        .order_by(Conversation.created_at.desc())
        .limit(50)
    ).all()
    return [
        {"id": str(row.id), "title": row.title, "created_at": row.created_at.isoformat()}
        for row in rows
    ]


@router.get("/conversations/{conv_id}")
def get_conversation(
    conv_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = db.get(Conversation, conv_id)
    if conversation is None or conversation.user_id != user.id:
        raise HTTPException(404, "Percakapan tidak ditemukan")
    messages = db.scalars(
        select(Message)
        .where(Message.conversation_id == conv_id)
        .order_by(Message.created_at)
    ).all()
    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "messages": [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "citations": message.citations or [],
            }
            for message in messages
        ],
    }


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _decode_image(data_url: str | None) -> str | None:
    if not data_url:
        return None
    match = _IMAGE_DATA_URL.match(data_url)
    if not match:
        raise HTTPException(400, "Gambar harus berformat PNG, JPEG, atau WebP")
    encoded = match.group(2)
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(400, "Data gambar tidak valid")
    if len(raw) > get_settings().max_image_bytes:
        raise HTTPException(413, "Ukuran gambar maksimal 5 MB")
    return encoded


def _history_rows(db: Session, conversation_id: UUID) -> list[dict]:
    rows = db.scalars(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(6)
    ).all()
    return [
        {"role": row.role, "content": row.content[:1200]}
        for row in reversed(rows)
    ]


def _build_retrieval_query(question: str, history: list[dict]) -> str:
    """Perluas alias kantor, tetapi jangan mencampur topik lama ke pertanyaan baru."""
    parts: list[str] = []
    if _FOLLOW_UP.search(question) or len(question.split()) <= 3:
        previous = [row["content"] for row in history if row["role"] == "user"][-1:]
        parts.extend(previous)
    parts.append(question)
    lowered = question.lower()
    if "komdigi medan" in lowered and "bblsdm" not in lowered:
        parts.append("BBLSDM Komdigi Medan Balai Besar")
    if re.search(r"\b(?:micro\s*skill|mikro\s*skill)\b", lowered):
        parts.append("Microskill Mikroskill Micro Skill pelatihan mandiri Digital Talent Scholarship")
    if re.search(r"\b(?:digitalent|digital\s+talent|dts)\b", lowered):
        parts.append("Digitalent Digital Talent Scholarship DTS pelatihan digital")
    return "\n".join(parts)[-2400:]


def _sanitize_generated_answer(answer: str, citation_count: int) -> str:
    """Buang penanda sumber yang tidak mungkin diverifikasi oleh UI."""
    answer = re.sub(r"\s*\[n\]", "", answer, flags=re.IGNORECASE)
    if citation_count == 0:
        return re.sub(r"\s*\[\d+\]", "", answer)

    def valid_marker(match: re.Match) -> str:
        return match.group(0) if int(match.group(1)) <= citation_count else ""

    return re.sub(r"\s*\[(\d+)\]", valid_marker, answer)


@router.post("/chat")
async def chat(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    question = body.question.strip()
    if not question:
        raise HTTPException(400, "Pertanyaan kosong")
    if len(question) > settings.max_question_chars:
        raise HTTPException(
            400, f"Pertanyaan terlalu panjang (maks {settings.max_question_chars} karakter)"
        )
    image_base64 = _decode_image(body.image_data_url)

    if body.conversation_id:
        conversation = db.get(Conversation, body.conversation_id)
        if conversation is None or conversation.user_id != user.id:
            raise HTTPException(404, "Percakapan tidak ditemukan")
        history = _history_rows(db, conversation.id)
    else:
        conversation = Conversation(user_id=user.id, title=question[:80])
        db.add(conversation)
        db.flush()
        history = []

    db.add(Message(conversation_id=conversation.id, role="user", content=question))
    db.commit()
    conversation_id = conversation.id

    classification = classify_question(question)
    deterministic_answer = None
    deterministic_kind = None
    if classification == "greeting" and not image_base64:
        deterministic_answer = GREETING_ANSWER
        deterministic_kind = "greeting"
    elif classification == "out_of_scope":
        deterministic_answer = OUT_OF_SCOPE_ANSWER
        deterministic_kind = "out_of_scope"
    elif classification == "restricted":
        deterministic_answer = RESTRICTED_ANSWER
        deterministic_kind = "restricted"
    elif classification == "capability" and not image_base64:
        deterministic_answer = build_capability_answer(question)
        deterministic_kind = "capability"

    hits = []
    if (
        deterministic_answer is None
        and not image_base64
        and classification != "capability"
    ):
        retrieval_query = _build_retrieval_query(question, history)
        try:
            hits = retrieve(db, retrieval_query)
        except RuntimeError as exc:
            log.exception("Retrieval lokal gagal")
            raise HTTPException(503, str(exc))

        if not hits:
            if classification == "unknown":
                deterministic_answer = OUT_OF_SCOPE_ANSWER
                deterministic_kind = "out_of_scope"
            else:
                deterministic_answer = NOT_FOUND_ANSWER
                deterministic_kind = "not_found"

    citations = citations_from_hits(hits)
    if deterministic_answer is None and not image_base64:
        verified = build_verified_answer(question, hits)
        if verified is not None:
            deterministic_answer = verified.text
            deterministic_kind = "verified"
            hits = verified.hits
            citations = citations_from_hits(hits)

    async def event_stream():
        session = get_sessionmaker()()
        try:
            if deterministic_answer is not None:
                message = Message(
                    conversation_id=conversation_id,
                    role="assistant",
                    content=deterministic_answer,
                    citations=citations if deterministic_kind == "verified" else [],
                    usage={"provider": "deterministic", "kind": deterministic_kind},
                )
                session.add(message)
                session.commit()
                yield _sse({"type": "delta", "text": deterministic_answer})
                yield _sse(
                    {
                        "type": "done",
                        "message_id": str(message.id),
                        "citations": citations if deterministic_kind == "verified" else [],
                        "not_found": deterministic_kind == "not_found",
                        "out_of_scope": deterministic_kind == "out_of_scope",
                        "restricted": deterministic_kind == "restricted",
                        "conversation_id": str(conversation_id),
                    }
                )
                return

            result = AnswerResult()
            try:
                prompt = build_user_message(
                    question,
                    hits,
                    history=history,
                    image_attached=bool(image_base64),
                    capability_question=classification == "capability",
                )
                if image_base64:
                    yield _sse(
                        {
                            "type": "status",
                            "text": "Model vision sedang membaca objek dan teks pada gambar…",
                        }
                    )
                async for delta in stream_answer(prompt, result, image_base64=image_base64):
                    yield _sse({"type": "delta", "text": delta})
            except RuntimeError as exc:
                log.exception("Model lokal gagal")
                yield _sse({"type": "error", "detail": str(exc)})
                return

            if not result.text.strip():
                yield _sse({"type": "error", "detail": "KOMI tidak menghasilkan jawaban. Coba lagi."})
                return

            sanitized = _sanitize_generated_answer(result.text, len(citations))
            if sanitized != result.text:
                result.text = sanitized
                yield _sse({"type": "replace", "text": sanitized})

            message = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=result.text,
                citations=citations,
                usage=result.usage,
            )
            session.add(message)
            session.commit()
            yield _sse(
                {
                    "type": "done",
                    "message_id": str(message.id),
                    "citations": citations,
                    "not_found": False,
                    "conversation_id": str(conversation_id),
                }
            )
        finally:
            session.close()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-store", "X-Accel-Buffering": "no"},
    )
