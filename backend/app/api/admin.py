"""Ringkasan operasional yang hanya dapat dilihat admin."""

import httpx
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.config import get_settings
from app.db import get_db
from app.models import AuditLog, Conversation, Document, Feedback, Message, User

router = APIRouter(
    prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)]
)


@router.get("/status")
def status(db: Session = Depends(get_db)):
    settings = get_settings()
    model_names: set[str] = set()
    ollama_online = False
    try:
        response = httpx.get(
            f"{settings.ollama_base_url.rstrip('/')}/api/tags", timeout=3
        )
        response.raise_for_status()
        model_names = {
            model.get("name", "") for model in response.json().get("models", [])
        }
        ollama_online = True
    except (httpx.HTTPError, ValueError):
        pass

    def installed(name: str) -> bool:
        base = name.split(":", 1)[0]
        return any(item == name or item.split(":", 1)[0] == base for item in model_names)

    return {
        "ollama_online": ollama_online,
        "chat_model": settings.model_id,
        "chat_model_installed": installed(settings.model_id),
        "vision_model": settings.vision_model_id,
        "vision_model_installed": installed(settings.vision_model_id),
        "embedding_model": settings.embedding_model,
        "embedding_model_installed": installed(settings.embedding_model),
        "documents": db.scalar(select(func.count()).select_from(Document).where(Document.is_active)) or 0,
        "employees": db.scalar(select(func.count()).select_from(User).where(User.is_active)) or 0,
        "conversations": db.scalar(select(func.count()).select_from(Conversation)) or 0,
        "answers": db.scalar(
            select(func.count()).select_from(Message).where(Message.role == "assistant")
        )
        or 0,
        "feedback_negative": db.scalar(
            select(func.count()).select_from(Feedback).where(Feedback.rating == -1)
        )
        or 0,
        "audit_events": db.scalar(select(func.count()).select_from(AuditLog)) or 0,
    }


@router.get("/audit-logs")
def audit_logs(
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(AuditLog, User)
        .outerjoin(User, User.id == AuditLog.actor_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
    ).all()
    return [
        {
            "id": str(event.id),
            "created_at": event.created_at.isoformat(),
            "action": event.action,
            "actor": (
                {
                    "id": str(actor.id),
                    "display_name": actor.display_name,
                    "email": actor.email,
                }
                if actor
                else None
            ),
            "target_type": event.target_type,
            "target_id": event.target_id,
            "detail": event.detail or {},
            "ip_address": event.ip_address,
        }
        for event, actor in rows
    ]
