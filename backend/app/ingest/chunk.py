"""Chunking sadar-paragraf.

Estimasi token memakai aturan praktis +-4 karakter/token (cukup akurat untuk
teks Indonesia; kita tidak butuh presisi tokenizer di tahap ini).
Parameter default: 800 token per chunk, overlap 120 token — lihat ARCHITECTURE.md §3.
"""

_SENTINEL = "\x00"


def _est_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def chunk_text(text: str, chunk_tokens: int = 800, overlap_tokens: int = 120) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    current: list[str] = []
    current_tokens = 0

    for para in paragraphs:
        p_tokens = _est_tokens(para)

        # Paragraf tunggal yang terlalu panjang: potong per kalimat.
        if p_tokens > chunk_tokens:
            if current:
                chunks.append("\n\n".join(current))
                current, current_tokens = [], 0
            chunks.extend(_split_long_paragraph(para, chunk_tokens))
            continue

        if current_tokens + p_tokens > chunk_tokens and current:
            chunks.append("\n\n".join(current))
            # Overlap: bawa ekor chunk sebelumnya ke chunk berikutnya.
            tail = _tail_by_tokens("\n\n".join(current), overlap_tokens)
            current = [tail] if tail else []
            current_tokens = _est_tokens(tail) if tail else 0

        current.append(para)
        current_tokens += p_tokens

    if current:
        chunks.append("\n\n".join(current))

    return [c for c in chunks if c.strip()]


def _split_long_paragraph(para: str, chunk_tokens: int) -> list[str]:
    limit_chars = chunk_tokens * 4
    # Sisip sentinel setelah tiap titik-spasi agar titik tetap menempel di kalimatnya.
    sentences = para.replace(". ", "." + _SENTINEL).split(_SENTINEL)
    out: list[str] = []
    buf = ""
    for s in sentences:
        if len(buf) + len(s) > limit_chars and buf:
            out.append(buf.strip())
            buf = ""
        buf += s + " "
    if buf.strip():
        out.append(buf.strip())
    return out


def _tail_by_tokens(text: str, tokens: int) -> str:
    chars = tokens * 4
    if len(text) <= chars:
        return text
    tail = text[-chars:]
    # Mulai dari kalimat utuh bila memungkinkan.
    dot = tail.find(". ")
    return tail[dot + 2 :] if dot != -1 else tail
