"""Pencarian cosine lokal untuk knowledge base SQLite."""

import math
import re
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ingest.embed import embed_query
from app.models import Chunk, Document


@dataclass
class RetrievedChunk:
    chunk_id: UUID
    content: str
    similarity: float
    doc_title: str
    source_url: str | None
    published_date: str | None
    category: str | None
    era: str | None
    access_level: str


def _dot(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        return -1.0
    return sum(a * b for a, b in zip(left, right))


def _tokens(text: str) -> set[str]:
    stopwords = {
        "apa", "berapa", "siapa", "yang", "dan", "atau", "dari", "untuk",
        "pada", "dengan", "tahun", "kantor", "ini", "itu", "adalah", "per",
    }
    tokens = {
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 2 or token.isdigit()
        if token not in stopwords
    }
    # Bentuk penulisan di pertanyaan pegawai dan dokumen lama sering berbeda.
    # Perluasan ini mempertahankan pencarian berbasis dokumen tanpa hardcode jawaban.
    if tokens & {"microskill", "mikroskill"} or {"micro", "skill"} <= tokens:
        tokens.update({"microskill", "mikroskill", "micro", "skill"})
    if "digitalent" in tokens or {"digital", "talent"} <= tokens or "dts" in tokens:
        tokens.update({"digitalent", "digital", "talent", "dts"})
    return tokens


def retrieve(
    db: Session,
    question: str,
    top_k: int | None = None,
    threshold: float | None = None,
    access_levels: set[str] | None = None,
) -> list[RetrievedChunk]:
    settings = get_settings()
    top_k = top_k or settings.top_k
    threshold = threshold if threshold is not None else settings.similarity_threshold
    access_levels = access_levels or {"public", "internal"}

    query_vector = embed_query(question)
    rows = db.execute(
        select(Chunk, Document)
        .join(Document, Chunk.document_id == Document.id)
        .where(Chunk.is_active, Document.is_active)
    ).all()

    query_tokens = _tokens(question)
    searchable: list[tuple[Chunk, Document, set[str], set[str]]] = []
    for chunk, document in rows:
        meta = document.meta or {}
        if meta.get("access_level", "public") not in access_levels:
            continue
        searchable.append((chunk, document, _tokens(chunk.content), _tokens(document.title)))

    document_frequency = {
        token: sum(token in content_tokens or token in title_tokens for _, _, content_tokens, title_tokens in searchable)
        for token in query_tokens
    }
    token_weight = {
        token: math.log((len(searchable) + 1) / (frequency + 1)) + 1
        for token, frequency in document_frequency.items()
    }
    total_weight = sum(token_weight.values()) or 1.0

    scored: list[tuple[float, float, Chunk, Document]] = []
    for chunk, document, content_tokens, title_tokens in searchable:
        similarity = _dot(query_vector, chunk.embedding or [])
        lexical = sum(
            weight for token, weight in token_weight.items() if token in content_tokens
        ) / total_weight
        title_match = sum(
            weight for token, weight in token_weight.items() if token in title_tokens
        ) / total_weight
        rank_score = similarity + (0.28 * lexical) + (0.20 * title_match)
        if similarity >= threshold or lexical >= 0.45 or title_match >= 0.5:
            scored.append((rank_score, similarity, chunk, document))

    hits: list[RetrievedChunk] = []
    chunks_per_document: dict[UUID, int] = {}
    for _, similarity, chunk, document in sorted(scored, key=lambda row: row[0], reverse=True):
        if chunks_per_document.get(document.id, 0) >= 2:
            continue
        meta = document.meta or {}
        hits.append(
            RetrievedChunk(
                chunk_id=chunk.id,
                content=chunk.content,
                similarity=similarity,
                doc_title=document.title,
                source_url=meta.get("source_url"),
                published_date=meta.get("published_date"),
                category=meta.get("category"),
                era=meta.get("organization_name_era"),
                access_level=meta.get("access_level", "public"),
            )
        )
        chunks_per_document[document.id] = chunks_per_document.get(document.id, 0) + 1
        if len(hits) >= top_k:
            break
    return hits
