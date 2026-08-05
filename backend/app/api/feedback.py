from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.models import Conversation, Feedback, Message, User

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


class FeedbackRequest(BaseModel):
    message_id: UUID
    rating: int  # 1 = membantu, -1 = tidak membantu
    comment: str | None = None

    @field_validator("rating")
    @classmethod
    def _rating_valid(cls, value: int) -> int:
        if value not in (1, -1):
            raise ValueError("rating harus 1 atau -1")
        return value

    @field_validator("comment")
    @classmethod
    def _comment_valid(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) > 1000:
            raise ValueError("komentar maksimal 1000 karakter")
        return cleaned or None


@router.post("")
def submit_feedback(
    body: FeedbackRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Pengguna hanya boleh memberi umpan balik pada jawaban AI di percakapannya sendiri.
    message = db.scalar(
        select(Message)
        .join(Conversation, Conversation.id == Message.conversation_id)
        .where(
            Message.id == body.message_id,
            Message.role == "assistant",
            Conversation.user_id == user.id,
        )
    )
    if message is None:
        raise HTTPException(404, "Pesan tidak ditemukan")

    feedback = Feedback(
        message_id=body.message_id,
        rating=body.rating,
        comment=body.comment,
    )
    db.add(feedback)
    db.commit()
    return {"status": "tersimpan", "id": str(feedback.id)}
