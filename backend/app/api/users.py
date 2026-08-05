"""Manajemen akun pegawai dan undangan registrasi oleh admin."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import hash_password, password_strength_error, require_admin
from app.audit import record_audit
from app.config import get_settings
from app.db import get_db
from app.models import RegistrationInvite, User

router = APIRouter(
    prefix="/api/users", tags=["users"], dependencies=[Depends(require_admin)]
)


class UserCreate(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    display_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=12, max_length=128)


class PasswordReset(BaseModel):
    password: str = Field(min_length=12, max_length=128)


class InvitationCreate(BaseModel):
    email: str = Field(min_length=3, max_length=254)


def _row(user: User) -> dict:
    return {
        "id": str(user.id),
        "email": user.email,
        "display_name": user.display_name,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat(),
    }


@router.get("")
def list_users(db: Session = Depends(get_db)):
    users = db.scalars(select(User).order_by(User.role, User.display_name)).all()
    return [_row(user) for user in users]


@router.post("", status_code=201)
def create_user(
    body: UserCreate,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    email = body.email.lower().strip()
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(409, "Email sudah terdaftar")
    if problem := password_strength_error(body.password):
        raise HTTPException(422, problem)
    user = User(
        email=email,
        display_name=body.display_name.strip(),
        password_hash=hash_password(body.password),
        role="employee",
        is_active=True,
    )
    db.add(user)
    db.flush()
    record_audit(
        db,
        actor=admin,
        action="admin.user_created",
        target_type="account",
        target_id=str(user.id),
        detail={"email": email},
        request=request,
    )
    db.commit()
    db.refresh(user)
    return _row(user)


def _invite_row(invite: RegistrationInvite) -> dict:
    now = datetime.now(timezone.utc)
    expires_at = invite.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if invite.used_at:
        state = "used"
    elif not invite.is_active:
        state = "revoked"
    elif expires_at <= now:
        state = "expired"
    else:
        state = "pending"
    return {
        "id": str(invite.id),
        "email": invite.email,
        "status": state,
        "expires_at": invite.expires_at.isoformat(),
        "created_at": invite.created_at.isoformat(),
    }


@router.get("/invitations")
def list_invitations(db: Session = Depends(get_db)):
    invites = db.scalars(
        select(RegistrationInvite)
        .order_by(RegistrationInvite.created_at.desc())
        .limit(50)
    ).all()
    return [_invite_row(invite) for invite in invites]


@router.post("/invitations", status_code=201)
def create_invitation(
    body: InvitationCreate,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    email = body.email.lower().strip()
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise HTTPException(422, "Format email tidak valid")
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email sudah memiliki akun")

    previous = db.scalars(
        select(RegistrationInvite).where(
            RegistrationInvite.email == email,
            RegistrationInvite.is_active,
            RegistrationInvite.used_at.is_(None),
        )
    ).all()
    for invite in previous:
        invite.is_active = False

    code = f"KOMI-{secrets.token_urlsafe(18)}"
    settings = get_settings()
    invitation = RegistrationInvite(
        email=email,
        code_hash=hashlib.sha256(code.encode("utf-8")).hexdigest(),
        created_by_id=admin.id,
        expires_at=datetime.now(timezone.utc)
        + timedelta(hours=settings.invitation_expire_hours),
        is_active=True,
    )
    db.add(invitation)
    db.flush()
    record_audit(
        db,
        actor=admin,
        action="admin.invitation_created",
        target_type="invitation",
        target_id=str(invitation.id),
        detail={"email": email, "expires_at": invitation.expires_at.isoformat()},
        request=request,
    )
    db.commit()
    db.refresh(invitation)
    result = _invite_row(invitation)
    result["code"] = code
    return result


@router.delete("/invitations/{invitation_id}")
def revoke_invitation(
    invitation_id: UUID,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    invitation = db.get(RegistrationInvite, invitation_id)
    if invitation is None:
        raise HTTPException(404, "Undangan tidak ditemukan")
    if invitation.used_at:
        raise HTTPException(400, "Undangan sudah digunakan")
    invitation.is_active = False
    record_audit(
        db,
        actor=admin,
        action="admin.invitation_revoked",
        target_type="invitation",
        target_id=str(invitation.id),
        detail={"email": invitation.email},
        request=request,
    )
    db.commit()
    return {"status": "revoked"}


@router.put("/{user_id}/password")
def reset_password(
    user_id: UUID,
    body: PasswordReset,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "Akun tidak ditemukan")
    if problem := password_strength_error(body.password):
        raise HTTPException(422, problem)
    user.password_hash = hash_password(body.password)
    user.session_version = int(user.session_version or 0) + 1
    record_audit(
        db,
        actor=admin,
        action="admin.password_reset",
        target_type="account",
        target_id=str(user.id),
        detail={"email": user.email},
        request=request,
    )
    db.commit()
    return {"status": "updated"}


@router.delete("/{user_id}")
def deactivate_user(
    user_id: UUID,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "Akun tidak ditemukan")
    if user.id == admin.id:
        raise HTTPException(400, "Admin tidak dapat menonaktifkan akunnya sendiri")
    user.is_active = False
    user.session_version = int(user.session_version or 0) + 1
    record_audit(
        db,
        actor=admin,
        action="admin.user_deactivated",
        target_type="account",
        target_id=str(user.id),
        detail={"email": user.email},
        request=request,
    )
    db.commit()
    return {"status": "nonaktif"}
