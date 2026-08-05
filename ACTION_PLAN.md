# To-do DigiAsisten / KOMI

Terakhir diperbarui: 6 Agustus 2026.

## Selesai di kode

- [x] Ganti nama menjadi DigiAsisten, KOMI, dan "Tanya KOMI".
- [x] Terapkan logo dan identitas biru-kuning BBLSDM.
- [x] Migrasi AI ke Ollama lokal gratis (`gemma3:1b` teks, `gemma3:4b` gambar, `embeddinggemma`).
- [x] Migrasi database ke SQLite lokal; hapus ketergantungan Supabase/pgvector.
- [x] Chat streaming, riwayat percakapan, stop generation, dan sitasi.
- [x] Voice input/output browser serta wake phrase "Halo KOMI".
- [x] Analisis gambar PNG/JPEG/WebP dengan batas 5 MB.
- [x] Guardrail topik, prompt injection, data tidak ditemukan, dan privasi.
- [x] Role admin/pegawai, cookie HttpOnly, rate limit login, akun aktif/nonaktif.
- [x] Login dan registrasi beridentitas BBLSDM; registrasi hanya melalui undangan admin sekali pakai.
- [x] Pengaturan profil dan ganti kata sandi mandiri.
- [x] Pencabutan semua sesi, invalidasi token lama saat sandi berubah/reset, dan sesi baru untuk perangkat aktif.
- [x] Audit log login, akun, undangan, dan perubahan dokumen dengan penampil khusus admin.
- [x] Header CSP/HSTS produksi, pemeriksaan origin request, dan limiter login dengan memori terbatas.
- [x] Evaluator golden-set otomatis dengan skor rujukan, safety, dan waktu token pertama.
- [x] Template HTTPS intranet Caddy dan panduan deployment satu-domain.
- [x] Navigasi tab keyboard, focus trap mode suara, safe-area mobile, dan target sentuh mobile.
- [x] Sidebar desktop dapat diciutkan, drawer mobile dapat dibuka/ditutup, dan layout chat memenuhi layar desktop/tablet/ponsel.
- [x] Perbaiki routing pertanyaan natural/follow-up, pencarian kepala balai, jawaban kemampuan, serta penyaringan sumber yang benar-benar dipakai.
- [x] Optimalkan analisis gambar lokal: kompresi input, status proses, warm-up vision, antrean CPU, dan pembersihan sitasi visual yang tidak valid.
- [x] Admin dokumen dan pegawai; klasifikasi public/internal.
- [x] Upload PDF, DOCX, TXT, MD, dan URL HTTPS resmi.
- [x] Perbarui sumber publik 2026: regulasi, standar layanan, struktur, kepala balai, SKM, LAKIP, laporan tahunan.
- [x] Hapus provider/komponen berbayar dan kode TTS lama.
- [x] Optimalkan frontend: CSS turun dari sekitar 417 KB menjadi 27 KB; audit npm 0 kerentanan.
- [x] Tambah pengujian autentikasi, role, batas topik, ekstraksi dokumen, jawaban terverifikasi, dan tampilan responsif.

## Wajib dilakukan sebelum dipakai pegawai

- [x] Instal Ollama di drive D dan unduh model lokal (sekitar 5 GB total).
- [x] Jalankan `python -m app.setup_local`; konfigurasi `.env` aman sudah tersedia.
- [x] Jalankan ingest sumber resmi: 16 dokumen aktif/90 potongan; halaman DTS dinamis yang kosong dilewati dan digantikan artikel resmi yang dapat diekstrak.
- [ ] Hapus installer `D:\Temp\OllamaInstall\OllamaSetup.exe` setelah instalasi untuk mengembalikan sekitar 1,46 GB ruang drive D.
- [ ] Minta pimpinan menunjuk admin data dan menyetujui aturan klasifikasi.
- [ ] Dapatkan direktori nama-jabatan-unit kerja versi resmi tanpa data pribadi berlebih.
- [ ] Dapatkan laporan keuangan/kinerja yang memang boleh diakses pegawai; catat periode datanya.
- [ ] Isi 20–30 pertanyaan nyata dari pegawai ke golden set.
- [ ] Uji jawaban dengan 3 pegawai dan 1 admin; perbaiki pertanyaan yang salah/tidak terjawab.
- [ ] Ganti aset logo turunan dengan file logo master resmi bila tersedia.
- [ ] Aktifkan HTTPS dan `COOKIE_SECURE=true` bila diakses dari jaringan/komputer lain.
- [ ] Buat backup berkala `backend/data/digiasisten.db` dan dokumen sumber.

## Setelah MVP stabil

- [ ] OCR untuk PDF scan.
- [ ] Ganti Web Speech API dengan STT lokal (misalnya Whisper lokal) bila suara wajib sepenuhnya offline.
- [x] Audit log aktivitas admin dan perubahan dokumen.
- [ ] Reset password mandiri/SSO akun kantor.
- [ ] Dashboard pertanyaan tidak terjawab dan kualitas feedback.
- [ ] Hybrid search/reranker bila golden set belum mencapai 80%.
- [ ] PostgreSQL + pgvector hanya bila dokumen atau pengguna bersamaan sudah besar.

## Definition of Done

MVP layak diserahkan ketika model lokal aktif, semua sumber prioritas berhasil diindeks, golden set memenuhi target, hak akses diuji, backup dicoba dipulihkan, dan pimpinan menyetujui data internal yang digunakan.
