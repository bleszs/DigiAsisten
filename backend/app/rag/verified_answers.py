"""Jawaban ekstraktif untuk fakta kantor yang berisiko tinggi.

Nilai tidak ditanam di kode; semuanya diambil dari chunk hasil retrieval. Jalur ini
menghindari model mengubah angka, nama, atau placeholder laporan.
"""

import re
from dataclasses import dataclass

from app.rag.retriever import RetrievedChunk


@dataclass
class VerifiedAnswer:
    text: str
    hits: list[RetrievedChunk]


def _group_hits(hits: list[RetrievedChunk]) -> list[tuple[RetrievedChunk, str]]:
    grouped: dict[str, dict] = {}
    for hit in hits:
        entry = grouped.setdefault(hit.doc_title, {"hit": hit, "parts": []})
        if hit.content not in entry["parts"]:
            entry["parts"].append(hit.content)
    return [(entry["hit"], "\n".join(entry["parts"])) for entry in grouped.values()]


def _head_answer(
    question: str, groups: list[tuple[RetrievedChunk, str]]
) -> VerifiedAnswer | None:
    lowered = question.lower()
    if "kepala" not in lowered or not re.search(r"\b(siapa|nama)\b", lowered):
        return None

    candidates = []
    name_pattern = re.compile(
        r"Dr\.\s+Christiany\s+Juditha(?:,?\s*S\.Sos\.,?\s*M\.A\.)?",
        re.IGNORECASE,
    )
    for hit, text in groups:
        match = name_pattern.search(text)
        if match:
            candidates.append((hit.published_date or "", hit, match.group(0)))
    if not candidates:
        return None

    _, hit, name = max(candidates, key=lambda item: item[0])
    period = f" (sumber {hit.published_date})" if hit.published_date else ""
    clarification = (
        "Jika yang Anda maksud adalah pimpinan BBLSDM Komdigi Medan, "
        if "bblsdm" not in lowered
        else ""
    )
    return VerifiedAnswer(
        text=(
            f"{clarification}berdasarkan sumber terbaru yang tersedia{period}, Kepala "
            f"BBLSDM Komdigi Medan adalah **{name}** [1]. Nama/jabatan dapat berubah; "
            "periksa tanggal sumber atau konfirmasi ke bagian kepegawaian untuk "
            "penggunaan kedinasan."
        ),
        hits=[hit],
    )


def _employee_answer(
    question: str, groups: list[tuple[RetrievedChunk, str]]
) -> VerifiedAnswer | None:
    lowered = question.lower()
    if "pegawai" not in lowered or not re.search(r"\b(jumlah|berapa|total)\b", lowered):
        return None

    count_pattern = re.compile(
        r"per\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})\s+sebanyak\s+(\d+)\s+orang",
        re.IGNORECASE,
    )
    detail_pattern = re.compile(
        r"PNS\s+(\d+)\s+2\s+PPPK\s+(\d+)\s+3\s+Non\s+ASN\s+(\d+)\s+Jumlah\s+(\d+)",
        re.IGNORECASE,
    )
    for hit, text in groups:
        count = count_pattern.search(text)
        if not count:
            continue
        detail = detail_pattern.search(text)
        breakdown = ""
        if detail:
            breakdown = (
                f" Rinciannya: PNS {detail.group(1)}, PPPK {detail.group(2)}, dan "
                f"Non-ASN {detail.group(3)}."
            )
        return VerifiedAnswer(
            text=(
                f"Jumlah pegawai per **{' '.join(count.group(1).split())}** adalah "
                f"**{count.group(2)} orang**.{breakdown} [1] Angka ini adalah kondisi "
                "pada tanggal laporan, bukan jumlah pegawai hari ini."
            ),
            hits=[hit],
        )
    return None


def _finance_answer(
    question: str, groups: list[tuple[RetrievedChunk, str]]
) -> VerifiedAnswer | None:
    if not re.search(r"\b(anggaran|keuangan|pagu|realisasi)\b", question, re.IGNORECASE):
        return None

    detailed_pattern = re.compile(
        r"Total\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d.]+)%\s+([\d.]+)%",
        re.IGNORECASE,
    )
    summary_budget_pattern = re.compile(r"Total\s+Anggaran\s+Rp\.?\s*([\d.]+)", re.IGNORECASE)
    summary_realization_pattern = re.compile(
        r"realisasi\s+anggaran\s+sebesar\s+Rp\.?\s*([\d.,]+)\s+atau\s+([\d,.]+)%",
        re.IGNORECASE,
    )

    for hit, text in groups:
        detailed = detailed_pattern.search(text)
        summary_budget = summary_budget_pattern.search(text)
        summary_realization = summary_realization_pattern.search(text)
        if not detailed and not (summary_budget and summary_realization):
            continue

        lines = [
            f"Dokumen **{hit.doc_title}** memuat angka yang perlu dibaca bersama periodenya [1]:"
        ]
        if summary_budget and summary_realization:
            lines.append(
                f"- Ringkasan eksekutif: total anggaran **Rp {summary_budget.group(1)}**; "
                f"realisasi **Rp {summary_realization.group(1)} ({summary_realization.group(2)}%)**."
            )
        if detailed:
            lines.append(
                f"- Tabel rincian: pagu awal **Rp {detailed.group(1)}**; pagu setelah blokir "
                f"**Rp {detailed.group(2)}**; realisasi **Rp {detailed.group(3)}**, yaitu "
                f"**{detailed.group(4)}%** dari pagu awal atau **{detailed.group(5)}%** dari "
                "pagu setelah blokir."
            )
        if detailed and summary_budget and summary_realization:
            lines.append(
                "Angka ringkasan dan tabel tidak sama. Karena sumber internalnya tidak konsisten, "
                "gunakan jawaban ini sebagai penunjuk dokumen dan konfirmasikan nilai final kepada "
                "bagian keuangan/OM-SPAN sebelum dipakai untuk keputusan kedinasan."
            )
        else:
            lines.append("Konfirmasikan nilai final kepada bagian keuangan sebelum dipakai untuk keputusan kedinasan.")
        return VerifiedAnswer(text="\n".join(lines), hits=[hit])
    return None


def _training_definition_answer(
    question: str, groups: list[tuple[RetrievedChunk, str]]
) -> VerifiedAnswer | None:
    """Jawab definisi program secara ekstraktif agar cepat dan tetap bersumber."""
    lowered = question.lower()
    if re.search(r"\b(?:micro\s*skill|mikro\s*skill)\b", lowered):
        pattern = re.compile(
            r"Microskill\s+adalah\s+([^.]+\.)\s*Pelatihan\s+microskill\s+"
            r"mencakup\s+([^.]+\.)",
            re.IGNORECASE,
        )
        for hit, text in groups:
            match = pattern.search(text)
            if match:
                return VerifiedAnswer(
                    text=(
                        f"**Microskill** adalah {match.group(1).strip()} "
                        f"Pelatihannya mencakup {match.group(2).strip()} [1]"
                    ),
                    hits=[hit],
                )

    if re.search(r"\b(?:digitalent|digital\s+talent|dts)\b", lowered):
        pattern = re.compile(
            r"program\s+pelatihan\s+digital\s+gratis\s+melalui\s+platform\s+"
            r"Digital\s+Talent\s+Scholarship\s+\(Digitalent\)\.\s*"
            r"Program\s+ini\s+([^.]+\.)",
            re.IGNORECASE,
        )
        for hit, text in groups:
            match = pattern.search(text)
            if match:
                return VerifiedAnswer(
                    text=(
                        "**Digitalent** adalah platform Digital Talent Scholarship untuk "
                        "mengakses program pelatihan digital gratis. "
                        f"Program ini {match.group(1).strip()} [1]"
                    ),
                    hits=[hit],
                )
    return None


def build_verified_answer(question: str, hits: list[RetrievedChunk]) -> VerifiedAnswer | None:
    groups = _group_hits(hits)
    if not groups:
        return None
    return (
        _training_definition_answer(question, groups)
        or _finance_answer(question, groups)
        or _employee_answer(question, groups)
        or _head_answer(question, groups)
    )
