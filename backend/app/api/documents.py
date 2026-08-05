"""Endpoint admin untuk knowledge base publik dan internal yang diizinkan."""

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.audit import record_audit
from app.config import get_settings
from app.db import get_db
from app.models import Chunk, Document, User

router = APIRouter(
    prefix="/api/documents", tags=["documents"], dependencies=[Depends(require_admin)]
)

ALLOWED_CATEGORIES = {
    "organization",
    "personnel",
    "service",
    "training",
    "activity",
    "regulation",
    "faq",
    "finance",
    "internal_sop",
    "facilities",
    "performance",
}
ALLOWED_ACCESS_LEVELS = {"public", "internal"}


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Document, func.count(Chunk.id))
        .outerjoin(Chunk, (Chunk.document_id == Document.id) & Chunk.is_active)
        .where(Document.is_active)
        .group_by(Document.id)
        .order_by(Document.created_at.desc())
    ).all()
    return [
        {
            "id": str(document.id),
            "title": document.title,
            "category": (document.meta or {}).get("category"),
            "access_level": (document.meta or {}).get("access_level", "public"),
            "published_date": (document.meta or {}).get("published_date"),
            "source_url": (document.meta or {}).get("source_url"),
            "chunks": chunk_count,
            "embedding_model": document.embedding_model,
            "created_at": document.created_at.isoformat(),
        }
        for document, chunk_count in rows
    ]


@router.post("")
async def upload_document(
    request: Request,
    file: UploadFile | None = File(None),
    url: str | None = Form(None),
    title: str = Form(...),
    category: str = Form(...),
    access_level: str = Form("public"),
    published_date: str | None = Form(None),
    confirmed_no_sensitive: bool = Form(False),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if category not in ALLOWED_CATEGORIES:
        raise HTTPException(400, "Kategori dokumen tidak dikenali")
    if access_level not in ALLOWED_ACCESS_LEVELS:
        raise HTTPException(400, "Level akses harus public atau internal")
    if not confirmed_no_sensitive:
        raise HTTPException(
            400, "Konfirmasikan bahwa dokumen tidak memuat data sensitif atau rahasia"
        )
    if not title.strip() or len(title.strip()) > 180:
        raise HTTPException(400, "Judul wajib diisi dan maksimal 180 karakter")

    from app.ingest.pipeline import ingest_uploaded_bytes, ingest_url

    meta = {"access_level": access_level}
    if published_date:
        meta["published_date"] = published_date

    try:
        if file is not None:
            max_bytes = get_settings().max_document_bytes
            data = await file.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise HTTPException(413, "Ukuran dokumen maksimal 50 MB")
            document = ingest_uploaded_bytes(
                db,
                data=data,
                filename=file.filename or "dokumen",
                title=title.strip(),
                category=category,
                **meta,
            )
        elif url:
            document = ingest_url(
                db, url=url, title=title.strip(), category=category, **meta
            )
        else:
            raise HTTPException(400, "Sertakan file atau URL")
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))

    if document is None:
        raise HTTPException(
            422,
            "Ekstraksi teks gagal atau terlalu pendek. PDF hasil scan perlu dikonversi ke teks terlebih dahulu.",
        )
    record_audit(
        db,
        actor=admin,
        action="document.uploaded",
        target_type="document",
        target_id=str(document.id),
        detail={
            "title": document.title,
            "category": category,
            "access_level": access_level,
            "source": "file" if file is not None else "url",
        },
        request=request,
    )
    db.commit()
    return {"id": str(document.id), "title": document.title}


class ReindexResponse(BaseModel):
    id: str
    chunks: int


@router.post("/{doc_id}/reindex", response_model=ReindexResponse)
def reindex(
    doc_id: UUID,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    document = db.get(Document, doc_id)
    if document is None or not document.is_active:
        raise HTTPException(404, "Dokumen tidak ditemukan")
    from app.ingest.pipeline import reindex_document

    try:
        count = reindex_document(db, document)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    record_audit(
        db,
        actor=admin,
        action="document.reindexed",
        target_type="document",
        target_id=str(document.id),
        detail={"title": document.title, "chunks": count},
        request=request,
    )
    db.commit()
    return ReindexResponse(id=str(document.id), chunks=count)


@router.delete("/{doc_id}")
def delete_document(
    doc_id: UUID,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    document = db.get(Document, doc_id)
    if document is None or not document.is_active:
        raise HTTPException(404, "Dokumen tidak ditemukan")
    document.is_active = False
    db.execute(update(Chunk).where(Chunk.document_id == document.id).values(is_active=False))
    record_audit(
        db,
        actor=admin,
        action="document.deactivated",
        target_type="document",
        target_id=str(document.id),
        detail={"title": document.title},
        request=request,
    )
    db.commit()
    return {"status": "nonaktif", "id": str(document.id)}
