from uuid import uuid4

from app.rag.retriever import RetrievedChunk
from app.rag.verified_answers import build_verified_answer


def _hit(content: str, title: str = "Laporan Kinerja 2025") -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=uuid4(),
        content=content,
        similarity=0.8,
        doc_title=title,
        source_url="https://example.invalid/dokumen",
        published_date="2026",
        category="performance",
        era="komdigi",
        access_level="public",
    )


def test_employee_count_is_extracted_without_model():
    hit = _hit(
        "Jumlah Pegawai per 31 Desember 2025 sebanyak 47 orang. "
        "1 PNS 26 2 PPPK 16 3 Non ASN 5 Jumlah 47"
    )
    answer = build_verified_answer("Berapa jumlah pegawai?", [hit])
    assert answer is not None
    assert "47 orang" in answer.text
    assert "PPPK 16" in answer.text
    assert "[1]" in answer.text


def test_finance_conflict_is_reported_without_placeholder():
    hit = _hit(
        "capaian realisasi anggaran sebesar Rp. 13,962,306,143 atau 98,02%. "
        "Total Anggaran Rp. 17.507.036.000. "
        "Total 17,557,272,000 14,243,950,000 13,966,461,690 79.55% 98.41%"
    )
    answer = build_verified_answer("Berapa anggaran dan realisasi?", [hit])
    assert answer is not None
    assert "tidak sama" in answer.text
    assert "13,966,461,690" in answer.text
    assert "XXX" not in answer.text


def test_microskill_definition_is_extracted_from_document():
    hit = _hit(
        "Microskill adalah pelatihan secara mandiri (self-paced) yang berisi "
        "berbagai macam tema digital dan terbuka untuk umum. Pelatihan microskill "
        "mencakup modul pembelajaran, video pembelajaran dan quiz untuk meningkatkan "
        "keterampilan dasar dan literasi digital masyarakat."
    )
    answer = build_verified_answer("Apa itu micro skill?", [hit])
    assert answer is not None
    assert "pelatihan secara mandiri" in answer.text
    assert "modul pembelajaran" in answer.text


def test_digitalent_definition_is_extracted_from_document():
    hit = _hit(
        "BBLSDM Komdigi Medan mengajak masyarakat memanfaatkan program pelatihan "
        "digital gratis melalui platform Digital Talent Scholarship (Digitalent). "
        "Program ini terbuka untuk berbagai kalangan dan dirancang agar mudah diakses "
        "secara daring."
    )
    answer = build_verified_answer("Apakah kamu tahu Digitalent?", [hit])
    assert answer is not None
    assert "pelatihan digital gratis" in answer.text
    assert "berbagai kalangan" in answer.text
