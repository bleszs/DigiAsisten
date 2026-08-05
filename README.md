# DigiAsisten BBLSDM Komdigi Medan

DigiAsisten adalah aplikasi chat internal. Tanyakan urusan BBLSDM kepada **KOMI (Komdigi Intelligence)** melalui teks, suara, dokumen, atau gambar. Jawaban dibatasi ke knowledge base dan disertai sumber.

Versi ini dapat berjalan **gratis tanpa biaya API**: Gemma 3 dan EmbeddingGemma berjalan lokal melalui Ollama, data disimpan di SQLite, dan suara memakai kemampuan browser/perangkat.

## Mulai cepat

```powershell
# 1. Model lokal (setelah Ollama terinstal)
ollama pull gemma3:1b
ollama pull gemma3:4b
ollama pull embeddinggemma

# 2. Backend
cd D:\BBLSDM\backend
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m app.setup_local
..\.venv\Scripts\python.exe -m app.ingest --all
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

# 3. Jalankan aplikasi (frontend dan backend otomatis menyala bersama)
cd D:\BBLSDM\frontend
npm install
npm run dev
```

Buka `http://localhost:5173`. Lihat [ACTION_PLAN.md](ACTION_PLAN.md) untuk pekerjaan sebelum dipakai kantor dan [DATA_SOURCES.md](DATA_SOURCES.md) untuk dokumen yang harus dilengkapi.

`npm run dev` memeriksa backend pada port 8000 dan menyalakannya otomatis bila belum aktif. Gunakan `npm run dev:frontend` hanya bila backend memang dijalankan terpisah.

Admin dapat membuka **Kelola Dokumen → Akun pegawai** untuk membuat kode undangan. Pegawai memilih **Daftar dengan undangan** pada halaman awal, lalu dapat mengubah nama tampilan dan kata sandi melalui menu **Pengaturan**.

## Struktur

- `frontend/`: UI pegawai dan admin.
- `backend/app/`: API, autentikasi, RAG, ingest, dan prompt KOMI.
- `backend/data/`: database lokal (diabaikan Git).
- `deploy/`: template reverse proxy dan HTTPS intranet.
- `PRD.md`, `ARCHITECTURE.md`, `SECURITY.md`: spesifikasi dan kontrol operasional.
