"""Embedding gratis dan lokal melalui Ollama `/api/embed`."""

import math

import httpx

from app.config import get_settings


def _normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    return [value / norm for value in vector] if norm else vector


def _embed(inputs: list[str]) -> list[list[float]]:
    if not inputs:
        return []
    settings = get_settings()
    try:
        response = httpx.post(
            f"{settings.ollama_base_url.rstrip('/')}/api/embed",
            json={
                "model": settings.embedding_model,
                "input": inputs,
                "truncate": True,
                "keep_alive": settings.ollama_keep_alive,
            },
            timeout=180,
        )
        response.raise_for_status()
        embeddings = response.json().get("embeddings") or []
    except (httpx.HTTPError, ValueError) as exc:
        raise RuntimeError(
            "Embedding lokal belum siap. Pastikan Ollama aktif dan model "
            f"'{settings.embedding_model}' sudah diunduh."
        ) from exc

    if len(embeddings) != len(inputs):
        raise RuntimeError("Jumlah embedding dari Ollama tidak sesuai input")
    return [_normalize([float(value) for value in vector]) for vector in embeddings]


def embed_texts(texts: list[str]) -> list[list[float]]:
    # Batch kecil menjaga memori laptop tetap stabil saat ingest dokumen panjang.
    output: list[list[float]] = []
    for start in range(0, len(texts), 24):
        output.extend(_embed(texts[start : start + 24]))
    return output


def embed_query(question: str) -> list[float]:
    return _embed([question])[0]
