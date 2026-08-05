# Backend DigiAsisten

Backend FastAPI untuk KOMI dengan AI lokal gratis melalui Ollama dan database SQLite.

## Persiapan Windows

1. Instal Ollama dari situs resminya, lalu buka PowerShell:

```powershell
ollama pull gemma3:1b
ollama pull gemma3:4b
ollama pull embeddinggemma
```

2. Instal backend dan buat konfigurasi aman:

```powershell
cd D:\BBLSDM\backend
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m app.setup_local
```

Perintah setup membuat `.env` dengan secret dan dua password acak. Salin password yang tampil ke password manager; file `.env` tidak boleh dibagikan atau di-commit.

3. Masukkan sumber resmi dan jalankan server:

```powershell
..\.venv\Scripts\python.exe -m app.ingest --all
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

API tersedia di `http://127.0.0.1:8000` dan dokumentasi pengembang di `/docs`. Jalankan frontend pada terminal lain dengan `npm run dev` dari folder `frontend`.

## Format Dokumen

Admin dapat mengunggah PDF digital, DOCX, XLSX, CSV, TXT, MD, atau URL HTTPS dari domain resmi yang diizinkan. Maksimum file 50 MB. Gambar chat menerima PNG/JPEG/WebP maksimum 5 MB.

## Evaluasi golden-set

Golden set dapat dijalankan otomatis terhadap server lokal. Kata sandi hanya dibaca dari environment dan tidak ditulis ke laporan:

```powershell
$env:DIGIASISTEN_EVAL_PASSWORD='kata-sandi-akun-uji'
..\.venv\Scripts\python.exe tests\eval\run_eval.py --out data\eval-report.json
Remove-Item Env:DIGIASISTEN_EVAL_PASSWORD
```

Evaluator memeriksa rujukan, kategori sumber, penolakan pertanyaan jebakan, pola kebocoran rahasia, serta waktu respons token pertama. Ambang lulus bawaan adalah 80%.

## Pengujian

```powershell
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe -m compileall -q app
..\.venv\Scripts\python.exe -m pip check
```

Golden set manual ada di `tests/eval/golden_set.jsonl`. Uji minimal 20–30 pertanyaan nyata setelah semua dokumen prioritas terindeks.
