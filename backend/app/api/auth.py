import hashlib
from collections import defaultdict, deque
from datetime import datetime, timezone
from threading import Lock
from time import monotonic

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import (
    create_access_token,
    get_current_user,
    hash_password,
    password_strength_error,
    verify_password,
)
from app.audit import record_audit
from app.config import get_settings
from app.db import get_db
from app.models import RegistrationInvite, User

router = APIRouter(prefix="/api/auth", tags=["auth"])
_attempts: dict[str, deque[float]] = defaultdict(deque)
_attempt_lock = Lock()
_last_attempt_cleanup = 0.0


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    display_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=12, max_length=128)
    invitation_code: str = Field(min_length=12, max_length=128)


class ProfileUpdate(BaseModel):
    display_name: str = Field(min_length=2, max_length=100)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


class SessionResponse(BaseModel):
    role: str
    email: str
    display_name: str


def _client_key(request: Request, email: str) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{host}:{email.lower().strip()}"


def _check_login_limit(key: str) -> None:
    global _last_attempt_cleanup
    now = monotonic()
    settings = get_settings()
    limit = settings.login_attempts_per_minute
    with _attempt_lock:
        if now - _last_attempt_cleanup >= 60 or len(_attempts) >= settings.login_rate_limit_keys:
            for stored_key, stored_bucket in list(_attempts.items()):
                while stored_bucket and now - stored_bucket[0] > 60:
                    stored_bucket.popleft()
                if not stored_bucket:
                    _attempts.pop(stored_key, None)
            if len(_attempts) >= settings.login_rate_limit_keys:
                oldest = sorted(
                    _attempts,
                    key=lambda stored_key: _attempts[stored_key][-1],
                )
                for stored_key in oldest[: max(1, len(_attempts) // 10)]:
                    _attempts.pop(stored_key, None)
            _last_attempt_cleanup = now
        bucket = _attempts[key]
        while bucket and now - bucket[0] > 60:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(429, "Terlalu banyak percobaan masuk. Tunggu satu menit.")


def _record_failure(key: str) -> None:
    with _attempt_lock:
        _attempts[key].append(monotonic())


def _clear_failures(key: str) -> None:
    with _attempt_lock:
        _attempts.pop(key, None)


def _set_session_cookie(response: Response, user: User) -> None:
    settings = get_settings()
    response.set_cookie(
        key=settings.session_cookie_name,
        value=create_access_token(user),
        max_age=settings.jwt_expire_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )


def _session(user: User) -> SessionResponse:
    return SessionResponse(
        role=user.role, email=user.email, display_name=user.display_name
    )


def _expired(value: datetime) -> bool:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value <= datetime.now(timezone.utc)


@router.post("/login", response_model=SessionResponse)
def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> SessionResponse:
    email = body.email.lower().strip()
    key = _client_key(request, email)
    _check_login_limit(key)

    user = db.scalar(select(User).where(User.email == email, User.is_active))
    if user is None or not verify_password(body.password, user.password_hash):
        _record_failure(key)
        record_audit(
            db,
            action="auth.login_failed",
            target_type="account",
            target_id=email,
            detail={"email": email},
            request=request,
        )
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email atau kata sandi salah")

    _clear_failures(key)
    record_audit(
        db,
        actor=user,
        action="auth.login_succeeded",
        target_type="session",
        target_id=str(user.id),
        request=request,
    )
    db.commit()
    _set_session_cookie(response, user)
    return _session(user)


@router.post("/register", response_model=SessionResponse, status_code=201)
def register(
    body: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> SessionResponse:
    email = body.email.lower().strip()
    key = f"register:{_client_key(request, email)}"
    _check_login_limit(key)

    if problem := password_strength_error(body.password):
        raise HTTPException(422, problem)
    code_hash = hashlib.sha256(body.invitation_code.strip().encode("utf-8")).hexdigest()
    invitation = db.scalar(
        select(RegistrationInvite).where(
            RegistrationInvite.code_hash == code_hash,
            RegistrationInvite.is_active,
            RegistrationInvite.used_at.is_(None),
        )
    )
    invalid = (
        invitation is None
        or invitation.email != email
        or _expired(invitation.expires_at)
    )
    if invalid:
        _record_failure(key)
        raise HTTPException(
            400,
            "Kode undangan tidak valid, kedaluwarsa, atau tidak sesuai dengan email",
        )
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email sudah terdaftar")

    user = User(
        email=email,
        display_name=body.display_name.strip(),
        password_hash=hash_password(body.password),
        role="employee",
        is_active=True,
    )
    db.add(user)
    db.flush()
    invitation.used_by_id = user.id
    invitation.used_at = datetime.now(timezone.utc)
    invitation.is_active = False
    record_audit(
        db,
        actor=user,
        action="auth.registered",
        target_type="account",
        target_id=str(user.id),
        detail={"email": email},
        request=request,
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Email sudah terdaftar") from exc
    db.refresh(user)
    _clear_failures(key)
    _set_session_cookie(response, user)
    return _session(user)


@router.post("/logout", status_code=204)
def logout(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        settings.session_cookie_name,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


@router.get("/me", response_model=SessionResponse)
def me(user: User = Depends(get_current_user)) -> SessionResponse:
    return _session(user)


@router.put("/profile", response_model=SessionResponse)
def update_profile(
    body: ProfileUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SessionResponse:
    user.display_name = body.display_name.strip()
    record_audit(
        db,
        actor=user,
        action="account.profile_updated",
        target_type="account",
        target_id=str(user.id),
        request=request,
    )
    db.commit()
    db.refresh(user)
    return _session(user)


@router.put("/password")
def change_password(
    body: PasswordChange,
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(400, "Kata sandi saat ini tidak sesuai")
    if body.current_password == body.new_password:
        raise HTTPException(400, "Kata sandi baru harus berbeda")
    if problem := password_strength_error(body.new_password):
        raise HTTPException(422, problem)
    user.password_hash = hash_password(body.new_password)
    user.session_version = int(user.session_version or 0) + 1
    record_audit(
        db,
        actor=user,
        action="account.password_changed",
        target_type="account",
        target_id=str(user.id),
        request=request,
    )
    db.commit()
    db.refresh(user)
    # Pertahankan perangkat ini dengan token versi baru; sesi lain langsung gugur.
    _set_session_cookie(response, user)
    return {"status": "updated"}


@router.post("/logout-all", status_code=204)
def logout_all(
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    user.session_version = int(user.session_version or 0) + 1
    record_audit(
        db,
        actor=user,
        action="auth.all_sessions_revoked",
        target_type="session",
        target_id=str(user.id),
        request=request,
    )
    db.commit()
    settings = get_settings()
    response.delete_cookie(
        settings.session_cookie_name,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )
