from io import BytesIO

from openpyxl import Workbook

from app.ingest.extract import extract_csv, extract_xlsx


def test_extract_csv_with_semicolon():
    text = extract_csv(b"nama;jabatan\nSiti;Analis")
    assert "nama | jabatan" in text
    assert "Siti | Analis" in text


def test_extract_xlsx():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Direktori"
    sheet.append(["Nama", "Jabatan"])
    sheet.append(["Budi", "Pranata Humas"])
    output = BytesIO()
    workbook.save(output)

    text = extract_xlsx(output.getvalue())
    assert "Lembar: Direktori" in text
    assert "Budi | Pranata Humas" in text
