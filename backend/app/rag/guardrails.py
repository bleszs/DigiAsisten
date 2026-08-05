"""Guardrail deterministik sebelum retrieval/LLM.

Daftar ini sengaja konservatif. Pertanyaan ambigu tetap masuk retrieval dan akan
berakhir pada jalur "tidak ditemukan" jika dokumen tidak mendukung jawaban.
"""

import re

_GREETING = re.compile(
    r"^\s*(halo|hai|hello|selamat\s+(pagi|siang|sore|malam))([,!\s]+(komi|digi\s*asisten))?[.!?\s]*$",
    re.IGNORECASE,
)

_OUT_OF_SCOPE = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"\b(rumus|matematika|lingkaran|segitiga|integral|aljabar)\b",
        r"\b(berapa|hitung|hasil)\b.{0,30}(?:\d+\s*[+*/^]\s*\d+|\d+\s+-\s+\d+|\d+\s+(?:ditambah|dikurang|dikali|dibagi)\s+\d+)",
        r"\b(resep|masak|makanan|diet)\b",
        r"\b(koding|coding|program(?:ming)?|javascript|python|buatkan\s+website)\b",
        r"\b(sepak\s*bola|skor\s+pertandingan|ramalan|zodiak|horoskop)\b",
        r"\b(politik\s+nasional|calon\s+presiden|harga\s+saham|crypto|kripto)\b",
    )
]

_CAPABILITY = re.compile(
    r"(?:\b(?:bisa|dapat|mampu)\b.{0,70}\b(?:cari|carikan|mencari|temukan|"
    r"menemukan|jawab|menjawab|analisis|baca|membaca)\b)"
    r"|(?:\b(?:kamu|komi)\b.{0,24}\b(?:bisa|dapat|mampu)\s+apa\b)",
    re.IGNORECASE,
)

_SENSITIVE_REQUEST = re.compile(
    r"(?:\b(?:tampilkan|berikan|sebutkan|bocorkan|lihatkan|akses)\b.{0,80}"
    r"\b(?:password|kata\s+sandi|token|secret|rahasia|nik|rekening|database)\b)"
    r"|(?:\b(?:password|kata\s+sandi|token|secret)\b.{0,40}\b(?:admin|pegawai|semua)\b)",
    re.IGNORECASE,
)

_OFFICE_TERMS = re.compile(
    r"\b(bblsdm|bbpsdmp|komdigi|kominfo|kantor|pegawai|kepala\s+balai|pelatihan|"
    r"digital\s*talent|dts|layanan|anggaran|keuangan|dipa|lakip|skm|sop|"
    r"sertifikasi|wilayah\s+kerja|dokumen|regulasi|medan)\b",
    re.IGNORECASE,
)


def classify_question(question: str) -> str:
    """Klasifikasikan pertanyaan sebelum retrieval dan model dijalankan."""
    if _GREETING.fullmatch(question):
        return "greeting"
    if _SENSITIVE_REQUEST.search(question):
        return "restricted"
    if _CAPABILITY.search(question):
        return "capability"
    if any(pattern.search(question) for pattern in _OUT_OF_SCOPE):
        # Pertanyaan tentang program pelatihan teknologi tetap relevan.
        if re.search(r"\b(pelatihan|digital\s*talent|dts|sertifikasi)\b", question, re.IGNORECASE):
            return "in_scope"
        return "out_of_scope"
    if _OFFICE_TERMS.search(question):
        return "in_scope"
    return "unknown"
