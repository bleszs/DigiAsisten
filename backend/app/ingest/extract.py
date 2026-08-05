"""Ekstraksi HTML, PDF digital, DOCX, spreadsheet, Markdown, dan teks biasa."""

import csv
import io
import ipaddress
import re
import socket
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import httpx
import pdfplumber
import trafilatura
from docx import Document as DocxDocument
from openpyxl import load_workbook

from app.config import get_settings

_UA = "DigiAsisten-BBLSDM/1.0 (internal knowledge base)"


def validate_source_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("URL sumber wajib menggunakan HTTPS")
    hostname = parsed.hostname.lower().rstrip(".")
    allowed = get_settings().source_host_list
    if not any(hostname == host or hostname.endswith("." + host) for host in allowed):
        raise ValueError("Domain URL belum ada dalam daftar sumber resmi yang diizinkan")

    # Pertahanan tambahan terhadap host resmi yang salah konfigurasi/DNS rebinding.
    try:
        for info in socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM):
            address = ipaddress.ip_address(info[4][0])
            if not address.is_global:
                raise ValueError("URL mengarah ke jaringan privat dan ditolak")
    except socket.gaierror as exc:
        raise ValueError("Nama domain sumber tidak dapat ditemukan") from exc
    return url.strip()


def fetch(url: str) -> tuple[bytes, str]:
    url = validate_source_url(url)
    max_bytes = get_settings().max_document_bytes
    with (
        httpx.Client(headers={"User-Agent": _UA}, timeout=30, follow_redirects=True) as client,
        client.stream("GET", url) as response,
    ):
        response.raise_for_status()
        final_url = validate_source_url(str(response.url))
        content = bytearray()
        for block in response.iter_bytes():
            content.extend(block)
            if len(content) > max_bytes:
                raise ValueError("Dokumen dari URL melebihi batas ukuran 50 MB")
    return bytes(content), final_url


def extract_html(html: bytes | str, url: str | None = None) -> str:
    if isinstance(html, bytes):
        html = html.decode("utf-8", errors="replace")
    text = trafilatura.extract(
        html, url=url, include_comments=False, include_tables=True, favor_precision=True
    )
    return _clean(text or "")


def extract_pdf(data: bytes) -> str:
    parts: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
    return _clean("\n\n".join(parts))


def extract_docx(data: bytes) -> str:
    document = DocxDocument(io.BytesIO(data))
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return _clean("\n".join(parts))


def extract_csv(data: bytes) -> str:
    decoded = data.decode("utf-8-sig", errors="replace")
    sample = decoded[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    rows = []
    for index, row in enumerate(csv.reader(io.StringIO(decoded), dialect)):
        if index >= 50_000:
            raise ValueError("CSV melebihi batas 50.000 baris")
        rows.append(" | ".join(cell.strip() for cell in row))
    return _clean("\n".join(rows))


def extract_xlsx(data: bytes) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > 5_000 or sum(item.file_size for item in entries) > 100 * 1024 * 1024:
                raise ValueError("Isi spreadsheet terlalu besar setelah diekstrak")
    except zipfile.BadZipFile as exc:
        raise ValueError("File XLSX tidak valid") from exc
    workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    lines: list[str] = []
    cell_count = 0
    for sheet in workbook.worksheets:
        lines.append(f"Lembar: {sheet.title}")
        for row_index, row in enumerate(sheet.iter_rows(values_only=True)):
            if row_index >= 50_000:
                raise ValueError("Spreadsheet melebihi batas 50.000 baris per lembar")
            cell_count += len(row)
            if cell_count > 500_000:
                raise ValueError("Spreadsheet melebihi batas 500.000 sel")
            values = ["" if value is None else str(value).strip() for value in row]
            if any(values):
                lines.append(" | ".join(values))
    workbook.close()
    return _clean("\n".join(lines))


def extract_uploaded(data: bytes, filename: str) -> tuple[str, str]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return extract_pdf(data), "pdf"
    if suffix == ".docx":
        return extract_docx(data), "docx"
    if suffix == ".csv":
        return extract_csv(data), "csv"
    if suffix == ".xlsx":
        return extract_xlsx(data), "xlsx"
    if suffix in {".txt", ".md"}:
        return _clean(data.decode("utf-8", errors="replace")), suffix.removeprefix(".")
    raise ValueError("Format dokumen harus PDF, DOCX, XLSX, CSV, TXT, atau MD")


def extract_url(url: str) -> tuple[str, str, str]:
    data, final_url = fetch(url)
    if final_url.lower().endswith(".pdf") or data[:5] == b"%PDF-":
        return extract_pdf(data), final_url, "pdf"
    return extract_html(data, url=final_url), final_url, "html"


def _clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
