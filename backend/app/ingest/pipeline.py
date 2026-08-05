"""Pipeline ingest: teks -> chunk -> embedding -> DB.

Aturan:
- Dedup via SHA-256 konten: dokumen identik tidak di-ingest dua kali.
- Upload ulang sumber yang sama (source_url sama, konten beda) = versi baru;
  dokumen lama di-soft-delete (is_active=False) beserta chunk-nya.
- Hanya data PUBLIC (lihat DATA_SOURCES.md §1).
"""

import hashlib
import logging

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ingest.chunk import chunk_text
from app.ingest.embed import embed_texts
from app.ingest.extract import extract_uploaded, extract_url
from app.models import Chunk, Document

log = logging.getLogger(__name__)

MIN_TEXT_CHARS = 80  # halaman resmi pendek seperti kontak tetap bernilai untuk RAG


def ingest_text(db: Session, *, title: str, raw_text: str, meta: dict) -> Document | None:
    settings = get_settings()
    raw_text = raw_text.strip()

    if len(raw_text) < MIN_TEXT_CHARS:
        log.warning("Lewati '%s': teks terlalu pendek (%d karakter) — kemungkinan "
                    "ekstraksi gagal atau PDF hasil scan.", title, len(raw_text))
        return None

    content_hash = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
    existing = db.scalar(select(Document).where(Document.content_hash == content_hash))
    if existing:
        log.info("Lewati '%s': konten identik sudah ada (dokumen %s).", title, existing.id)
        return existing

    # Versi baru untuk source_url yang sama -> nonaktifkan versi lama.
    source_url = meta.get("source_url")
    if source_url:
        active_documents = db.scalars(select(Document).where(Document.is_active)).all()
        old_ids = [
            document.id
            for document in active_documents
            if (document.meta or {}).get("source_url") == source_url
        ]
        if old_ids:
            db.execute(update(Document).where(Document.id.in_(old_ids)).values(is_active=False))
            db.execute(update(Chunk).where(Chunk.document_id.in_(old_ids)).values(is_active=False))
            log.info("Nonaktifkan %d versi lama untuk %s", len(old_ids), source_url)

    meta.setdefault("access_level", "public")
    meta.setdefault("language", "id")
    meta.setdefault("status", "active")

    doc = Document(
        title=title,
        raw_text=raw_text,
        meta=meta,
        content_hash=content_hash,
        embedding_model=settings.embedding_model,
    )
    db.add(doc)
    db.flush()

    pieces = chunk_text(raw_text, settings.chunk_tokens, settings.chunk_overlap_tokens)
    # Judul disisipkan ke teks yang di-embed (bukan ke konten tersimpan) —
    # menajamkan kecocokan query pendek seperti "tugas dan fungsi".
    vectors = embed_texts([f"{title}\n{p}" for p in pieces])
    for i, (piece, vec) in enumerate(zip(pieces, vectors)):
        db.add(Chunk(document_id=doc.id, chunk_index=i, content=piece, embedding=vec))

    db.commit()
    log.info("Ingest '%s': %d chunk.", title, len(pieces))
    return doc


def ingest_url(db: Session, *, url: str, title: str, category: str, **extra_meta) -> Document | None:
    text, final_url, document_type = extract_url(url)
    meta = {
        "source": "situs_resmi",
        "source_url": final_url,
        "category": category,
        "document_type": document_type,
        **extra_meta,
    }
    return ingest_text(db, title=title, raw_text=text, meta=meta)


def ingest_uploaded_bytes(
    db: Session,
    *,
    data: bytes,
    filename: str,
    title: str,
    category: str,
    **extra_meta,
) -> Document | None:
    text, document_type = extract_uploaded(data, filename)
    meta = {
        "source": "upload_admin",
        "category": category,
        "document_type": document_type,
        "original_filename": filename,
        **extra_meta,
    }
    return ingest_text(db, title=title, raw_text=text, meta=meta)


def ingest_all(db: Session) -> dict:
    """Ingest semua sumber terdaftar di sources.py. Return ringkasan."""
    from app.ingest.sources import HTML_SOURCES, PDF_SOURCES

    ok, failed = 0, []
    for src in HTML_SOURCES + PDF_SOURCES:
        src = dict(src)
        url = src.pop("url")
        title = src.pop("title")
        category = src.pop("category")
        try:
            if ingest_url(db, url=url, title=title, category=category, **src):
                ok += 1
        except Exception as exc:  # satu sumber gagal jangan hentikan sisanya
            log.error("Gagal ingest %s: %s", url, exc)
            failed.append({"url": url, "error": str(exc)})
    return {"success": ok, "failed": failed}


def reindex_document(db: Session, doc: Document) -> int:
    """Re-chunk + re-embed dokumen dari raw_text tersimpan."""
    settings = get_settings()
    db.execute(update(Chunk).where(Chunk.document_id == doc.id).values(is_active=False))
    pieces = chunk_text(doc.raw_text, settings.chunk_tokens, settings.chunk_overlap_tokens)
    vectors = embed_texts([f"{doc.title}\n{p}" for p in pieces])
    for i, (piece, vec) in enumerate(zip(pieces, vectors)):
        db.add(Chunk(document_id=doc.id, chunk_index=i, content=piece, embedding=vec))
    doc.embedding_model = settings.embedding_model
    db.commit()
    return len(pieces)
