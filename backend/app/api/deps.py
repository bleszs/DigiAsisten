"""Autentikasi sesi HttpOnly dan pemeriksaan role."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

import bcrypt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import User

_bearer = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"
ISSUER = "digiasisten-bblsdm"
AUDIENCE = "pegawai-bblsdm"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def password_strength_error(password: str) -> str | None:
    """Kembalikan alasan kata sandi ditolak tanpa menyimpan nilainya."""
    if len(password) < 12:
        return "Kata sandi minimal 12 karakter"
    if len(password.encode("utf-8")) > 72:
        return "Kata sandi terlalu panjang"
    if not any(char.isalpha() for char in password) or not any(
        char.isdigit() for char in password
    ):
        return "Kata sandi harus mengandung huruf dan angka"
    return None


def create_access_token(user: User) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "sv": int(user.session_version or 0),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
        "iss": ISSUER,
        "aud": AUDIENCE,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def get_current_user(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    settings = get_settings()
    token = request.cookies.get(settings.session_cookie_name)
    if not token and creds is not None:
        token = creds.credentials
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Belum login")
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            issuer=ISSUER,
        )
        user_id = UUID(payload["sub"])
        session_version = int(payload["sv"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesi tidak valid atau sudah berakhir")

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Akun tidak aktif")
    if int(user.session_version or 0) != session_version:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesi sudah dicabut")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Hanya untuk admin")
    return user
