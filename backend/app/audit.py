"""Pencatatan peristiwa keamanan tanpa menyimpan rahasia pengguna."""

from typing import Any

from fastapi import Request
from sqlalchemy.orm import Session

from app.models import AuditLog, User


def client_ip(request: Request | None) -> str | None:
    if request is None:
        return None
    # Uvicorn menerapkan proxy-header hanya dari proxy tepercaya; nilai client
    # yang sudah dinormalisasi lebih aman daripada membaca header mentah di sini.
    return request.client.host[:64] if request.client else None


def record_audit(
    db: Session,
    *,
    action: str,
    target_type: str,
    actor: User | None = None,
    target_id: str | None = None,
    detail: dict[str, Any] | None = None,
    request: Request | None = None,
) -> AuditLog:
    """Tambahkan log ke transaksi saat ini; pemanggil tetap mengendalikan commit."""
    safe_detail = {
        str(key)[:80]: value
        for key, value in (detail or {}).items()
        if key.lower() not in {"password", "token", "code", "secret"}
    }
    event = AuditLog(
        actor_id=actor.id if actor else None,
        action=action[:120],
        target_type=target_type[:80],
        target_id=(target_id or "")[:120] or None,
        detail=safe_detail,
        ip_address=client_ip(request),
    )
    db.add(event)
    return event
