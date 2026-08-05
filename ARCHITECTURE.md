# Arsitektur DigiAsisten

## Ringkasan

```mermaid
flowchart LR
    U[Pegawai / Admin] -->|cookie HttpOnly| F[React + Vite]
    F -->|SSE chat, upload, riwayat| A[FastAPI]
    A --> G[Guardrail topik dan akses]
    G --> R[RAG lokal]
    R --> D[(SQLite: akun, dokumen, vektor, chat)]
    R --> O[Ollama: Gemma 3 1B/4B + EmbeddingGemma]
    F --> S[Speech API browser]
```

Semua komponen inti berjalan di komputer/jaringan kantor. Tidak ada API key AI dan isi pertanyaan tidak perlu dikirim ke penyedia model cloud.

## Stack

| Lapisan | Teknologi | Fungsi |
|---|---|---|
| UI | React 19, Vite 8, Tailwind 4 | chat, suara, gambar, admin |
| API | FastAPI, SQLAlchemy | auth, SSE, RAG, ingest |
| AI | Ollama + `gemma3:1b` / `gemma3:4b` | teks cepat / analisis gambar |
| Embedding | Ollama + `embeddinggemma` | pencarian semantik multilingual |
| Data | SQLite | penyimpanan lokal tanpa server DB |
| Ekstraksi | trafilatura, pdfplumber, python-docx, openpyxl | HTML, PDF, DOCX, XLSX, CSV, TXT, MD |

## Alur Jawaban

1. API memverifikasi cookie, akun aktif, role, ukuran input, dan tipe gambar.
2. Guardrail menangani salam dan menolak topik yang jelas di luar BBLSDM/Komdigi.
3. Pertanyaan serta konteks percakapan di-embed, lalu dibandingkan dengan chunk yang boleh diakses.
4. Jika skor bukti lemah, respons `not_found` dikirim tanpa meminta model menebak.
5. Jika bukti cukup, prompt menyertakan riwayat, konteks, dan gambar opsional ke Gemma 3.
6. Token dikirim bertahap melalui SSE, kemudian jawaban, sitasi, dan percakapan disimpan.

## Hak Akses

| Kemampuan | Pegawai | Admin |
|---|---:|---:|
| Chat, gambar, suara, riwayat | Ya | Ya |
| Membaca dokumen public/internal | Ya | Ya |
| Upload/nonaktifkan/reindeks dokumen | Tidak | Ya |
| Membuat akun dari undangan admin | Ya | Ya |
| Ubah profil dan kata sandi sendiri | Ya | Ya |
| Buat/cabut undangan, reset/nonaktifkan akun | Tidak | Ya |
| Melihat status model dan indeks | Tidak | Ya |

Pendaftaran bukan pendaftaran publik bebas: admin membuat kode sekali pakai yang di-hash, terikat ke satu email, dan kedaluwarsa dalam 48 jam. Token sesi disimpan sebagai cookie HttpOnly dengan `SameSite=Lax`; mode produksi wajib HTTPS dan `COOKIE_SECURE=true`.

## Kontrol Keamanan

- Password di-hash dengan bcrypt; password baru wajib minimal 12 karakter serta mengandung huruf dan angka.
- Pembatasan percobaan login per IP/email, validasi issuer/audience JWT, dan pengecekan akun aktif setiap request.
- CORS dan host allowlist; URL ingest hanya HTTPS dari domain resmi yang diizinkan dan ditolak bila mengarah ke IP privat.
- Maksimum dokumen 50 MB dan gambar 5 MB; tipe file diverifikasi.
- Instruksi di dalam dokumen diperlakukan sebagai data, bukan perintah.
- Gambar tidak disimpan ke database; hanya pertanyaan dan jawaban yang masuk riwayat.
- Dokumen sensitif memerlukan konfirmasi admin, tetapi kredensial, NIK, rekening, dan dokumen rahasia tetap dilarang.

## Endpoint Utama

- `POST /api/auth/login`, `POST /api/auth/register`, `POST /api/auth/logout`, `GET /api/auth/me`
- `PUT /api/auth/profile`, `PUT /api/auth/password`
- `POST /api/chat` (SSE), `GET /api/conversations`, `GET /api/conversations/{id}`
- `POST /api/feedback`
- Admin: `/api/documents`, `/api/users`, `/api/users/invitations`, `/api/admin/status`

## Kinerja

- Model dipanaskan saat startup dan dipertahankan di memori selama 30 menit.
- Respons menggunakan streaming dan UI menggabungkan update per animation frame.
- Model 1B menangani chat teks agar cepat; 4B dimuat hanya untuk gambar. Komputer dengan GPU kompatibel akan lebih cepat; konfigurasi CPU AVX2 tetap gratis dan lebih stabil pada perangkat ini.
- SQLite dan pencarian vektor in-process sesuai untuk knowledge base kantor kecil. Untuk ribuan dokumen/akses serentak, migrasikan ke PostgreSQL + pgvector.
