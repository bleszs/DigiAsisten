import asyncio
import logging
from contextlib import asynccontextmanager, suppress

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from app.api import admin, auth, chat, documents, feedback, users
from app.config import get_settings

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


def _upsert_seed_user(db, *, email: str, display_name: str, password: str, role: str):
    from app.api.deps import hash_password
    from app.models import User

    user = db.scalar(select(User).where(User.email == email.lower()))
    if user is None:
        db.add(
            User(
                email=email.lower(),
                display_name=display_name,
                password_hash=hash_password(password),
                role=role,
                is_active=True,
            )
        )


async def _warm_local_ai():
    try:
        from app.ingest.embed import embed_query
        from app.rag.llm import warm_model

        await asyncio.to_thread(embed_query, "informasi BBLSDM Komdigi Medan")
        await warm_model()
        log.info("KOMI siap: model chat dan embedding sudah dimuat")
    except Exception:
        log.warning(
            "AI lokal belum siap. Jalankan setup Ollama; aplikasi dan halaman admin tetap dapat dibuka.",
            exc_info=True,
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.db import Base, get_engine, get_sessionmaker
    from app.schema import ensure_legacy_schema

    settings = get_settings()
    settings.validate_runtime_security()
    engine = get_engine()
    ensure_legacy_schema(engine)
    Base.metadata.create_all(engine)

    db = get_sessionmaker()()
    try:
        _upsert_seed_user(
            db,
            email=settings.admin_email,
            display_name=settings.admin_display_name,
            password=settings.admin_password,
            role="admin",
        )
        _upsert_seed_user(
            db,
            email=settings.employee_email,
            display_name=settings.employee_display_name,
            password=settings.employee_password,
            role="employee",
        )
        db.commit()
    finally:
        db.close()

    warm_task = asyncio.create_task(_warm_local_ai())
    yield
    if not warm_task.done():
        warm_task.cancel()
        with suppress(asyncio.CancelledError):
            await warm_task


settings = get_settings()
app = FastAPI(
    title="DigiAsisten BBLSDM Komdigi Medan",
    lifespan=lifespan,
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url=None,
)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.host_list)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    origin = request.headers.get("origin")
    unsafe_method = request.method in {"POST", "PUT", "PATCH", "DELETE"}
    cross_site = request.headers.get("sec-fetch-site") == "cross-site"
    if unsafe_method and (
        cross_site or (origin is not None and origin not in settings.origin_list)
    ):
        response = JSONResponse(status_code=403, content={"detail": "Origin tidak diizinkan"})
    else:
        response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), geolocation=(), microphone=(self)"
    )
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; base-uri 'none'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'; "
        "img-src 'self' data: blob:; media-src 'self' blob:; "
        "style-src 'self' 'unsafe-inline'; script-src 'self'; "
        "connect-src 'self'; font-src 'self' data:"
    )
    if settings.environment == "production" and settings.cookie_secure:
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(feedback.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    online = False
    try:
        response = httpx.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags", timeout=2)
        online = response.is_success
    except httpx.HTTPError:
        pass
    return {"status": "ok", "ai_local": online}
