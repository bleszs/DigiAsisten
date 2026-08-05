# Panduan Pengembangan DigiAsisten

DigiAsisten adalah asisten internal BBLSDM Komdigi Medan. Botnya bernama KOMI (Komdigi Intelligence). Implementasi saat ini memakai React/Vite, FastAPI, SQLite, dan Ollama lokal (`gemma3:1b` untuk teks, `gemma3:4b` untuk gambar, serta `embeddinggemma`). Tidak ada provider AI berbayar.

## Perintah

```powershell
# Backend
cd backend
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m app.setup_local
..\.venv\Scripts\python.exe -m app.ingest --all
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

# Frontend (terminal lain)
cd frontend
npm install
npm run dev

# Verifikasi
cd backend
..\.venv\Scripts\python.exe -m pytest -q
cd ..\frontend
npm run build
```

## Aturan

1. Fakta kantor hanya berasal dari konteks terindeks dan harus memiliki sitasi.
2. Dokumen sensitif/rahasia, kredensial, NIK, rekening, dan data peserta tidak boleh diindeks.
3. Data internal memerlukan persetujuan dan metadata `access_level: internal`.
4. Pertahankan guardrail topik, prompt injection, dan jalur `not_found`.
5. Jangan menyimpan token di `localStorage`; sesi tetap pada cookie HttpOnly.
6. Perubahan model embedding mewajibkan reindeks seluruh dokumen.
7. UI dan pesan error untuk pengguna memakai Bahasa Indonesia.
8. Tanggal sumber wajib terlihat untuk fakta yang mudah berubah.
