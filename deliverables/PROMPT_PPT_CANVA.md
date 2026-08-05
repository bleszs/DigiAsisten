# Prompt ChatGPT Plus + Canva — Presentasi Akhir Magang DigiAsisten

Salin seluruh teks di dalam blok prompt berikut ke ChatGPT Plus yang telah terhubung dengan Canva. Sebelum mengirim, ganti bagian bertanda `[ISI ...]` dengan identitas Anda.

---

## Prompt utama

```text
Gunakan koneksi Canva untuk membuat presentasi profesional berbahasa Indonesia dalam format 16:9 dengan judul:

“PENGEMBANGAN DIGIASISTEN — TANYA KOMI: ASISTEN AI INTERNAL BERBASIS RAG LOKAL DI BBLSDM KOMDIGI MEDAN”

Presentasi ini merupakan presentasi akhir magang. Data presenter:
- Nama: [ISI NAMA LENGKAP]
- NIM/NIS/NPM: [ISI NOMOR IDENTITAS]
- Program studi/jurusan: [ISI PROGRAM STUDI ATAU JURUSAN]
- Institusi pendidikan: [ISI NAMA KAMPUS/SEKOLAH]
- Tempat magang: Balai Besar Pengembangan Sumber Daya Manusia Komunikasi dan Digital (BBLSDM Komdigi) Medan
- Periode magang: [ISI PERIODE MAGANG]
- Pembimbing lapangan: [ISI NAMA DAN JABATAN]
- Dosen/guru pembimbing: [ISI NAMA]
- Tahun: 2026

TUJUAN PRESENTASI
Jelaskan masalah yang ditemukan, gagasan solusi, proses pengembangan, arsitektur, fitur, keamanan, hasil pengujian, manfaat, keterbatasan, dan pengembangan berikutnya. Akhiri dengan sesi demonstrasi langsung web DigiAsisten. Target durasi presentasi 12–15 menit, dilanjutkan demo 4–6 menit dan tanya jawab.

ATURAN ISI
1. Jangan mengarang data, capaian, nama pegawai, angka keuangan, atau hasil pengujian yang tidak tercantum di prompt ini.
2. Jangan menyebut sistem sudah digunakan seluruh pegawai. Sebut sebagai MVP lokal yang siap untuk uji pengguna terbatas setelah persetujuan data dan deployment intranet.
3. Bedakan data autentikasi akun dengan direktori kepegawaian. Database akun sudah tersedia, tetapi direktori resmi nama–jabatan–unit lengkap masih perlu diminta dan disetujui.
4. Sebutkan bahwa 16 dokumen publik resmi/90 potongan telah diindeks per 6 Agustus 2026. Data yang cepat berubah harus selalu disertai periode sumber.
5. Pertanyaan di luar BBLSDM, misalnya rumus luas lingkaran, sengaja ditolak sebagai bagian dari guardrail.
6. Informasi sensitif seperti password, token, NIK, rekening, alamat pribadi, data kesehatan, dan dokumen rahasia dilarang masuk knowledge base.
7. Gunakan istilah “KOMI — Komdigi Intelligence” dan ajakan “Tanya KOMI”.
8. Jangan menggunakan kata-kata pemasaran berlebihan seperti revolusioner, sempurna, tanpa risiko, atau 100% akurat.

ARAH DESAIN CANVA
- Gaya visual: institusional modern, tenang, bersih, khas Komdigi Medan; bukan tiruan ChatGPT dan bukan tampilan AI generik.
- Palet: navy #073B67, biru #0877B9, cyan #22B8E6, kuning #FFC928, merah aksen #B52234, latar putih #F8FBFD.
- Font Canva: gunakan Inter atau Manrope; bila tidak tersedia gunakan Arial. Judul 34–44 pt, isi minimal 22–24 pt, caption minimal 16–18 pt.
- Gunakan ruang kosong yang cukup, maksimal 4–5 butir singkat per slide, kontras tinggi, tanpa paragraf panjang.
- Hindari glow, robot humanoid, otak neon, ilustrasi 3D generik, gradien berlebihan, glassmorphism, dan stok foto rapat kantor yang tidak relevan.
- Gunakan bentuk geometris sederhana yang terinspirasi logo Komdigi, garis alur, kartu data tipis, dan ikon outline yang konsisten.
- Sediakan area logo pada cover dan footer. Jangan menggambar ulang atau menciptakan logo. Gunakan placeholder “MASUKKAN LOGO RESMI” agar saya dapat mengunggah logo resmi sendiri.
- Tambahkan nomor slide dan footer kecil “DigiAsisten — Tanya KOMI | BBLSDM Komdigi Medan”.
- Untuk slide demo, gunakan bingkai browser/laptop kosong yang dapat saya ganti dengan tangkapan layar aplikasi.
- Sertakan speaker notes untuk setiap slide, berupa naskah bicara 35–70 kata, natural, bukan membaca isi slide mentah-mentah.

BUAT 18 SLIDE DENGAN STRUKTUR BERIKUT

SLIDE 1 — COVER
Judul: “DigiAsisten — Tanya KOMI”
Subjudul: “Asisten AI Internal Berbasis RAG Lokal untuk BBLSDM Komdigi Medan”
Tambahkan identitas presenter, program studi, institusi, periode magang, dan tahun. Visual utama berupa bentuk geometris Komdigi dan placeholder logo resmi. Jangan memenuhi cover dengan teks.

SLIDE 2 — KONTEKS MAGANG DAN AGENDA
Isi singkat:
- Tempat: BBLSDM Komdigi Medan
- Fokus proyek: akses informasi internal yang cepat dan bersumber
- Alur: masalah → solusi → pengembangan → hasil → demo
Visual: timeline horizontal lima tahap.

SLIDE 3 — LATAR BELAKANG MASALAH
Isi:
- Informasi tersebar pada situs, regulasi, laporan, SOP, dan dokumen unit kerja.
- Pencarian manual memerlukan waktu dan pengguna harus mengetahui lokasi dokumen.
- AI umum dapat menjawab di luar konteks atau membuat fakta tanpa bukti.
- Dokumen internal membutuhkan pembatasan akses dan perlindungan data.
Visual: diagram “dokumen tersebar → waktu pencarian → risiko jawaban tidak terverifikasi”.

SLIDE 4 — RUMUSAN MASALAH
Tampilkan tiga pertanyaan utama:
1. Bagaimana membantu pegawai menemukan informasi BBLSDM lebih cepat?
2. Bagaimana memastikan jawaban tetap dalam lingkup kantor dan memiliki sumber?
3. Bagaimana menyediakan AI tanpa biaya API serta menjaga data tetap lokal?
Visual: tiga kartu bernomor.

SLIDE 5 — TUJUAN DAN MANFAAT
Tujuan:
- Membangun asisten internal berbasis dokumen resmi.
- Menyediakan chat, suara, gambar, dan riwayat percakapan.
- Menerapkan akses admin/pegawai dan guardrail informasi.
Manfaat:
- Mengurangi waktu pencarian dokumen.
- Memudahkan akses sumber rujukan.
- Menjadi fondasi knowledge base kantor yang terkelola.
Visual: dua kolom “Tujuan” dan “Manfaat”.

SLIDE 6 — SOLUSI: DIGIASISTEN DAN KOMI
Isi:
- DigiAsisten adalah portal chat internal.
- KOMI berarti Komdigi Intelligence.
- Jawaban disusun dari hasil pencarian knowledge base, bukan ingatan bebas model.
- Jika bukti tidak cukup, KOMI menyatakan informasi belum tersedia.
Sertakan alur sederhana: pertanyaan → cari dokumen → susun jawaban → tampilkan sumber.

SLIDE 7 — PENGGUNA DAN RUANG LINGKUP
Buat tabel ringkas:
- Pegawai: chat, suara, gambar, riwayat, dokumen public/internal, pengaturan akun.
- Admin: seluruh kemampuan pegawai + dokumen, undangan, akun, audit, status AI.
- Publik: belum mendapat akses pada versi internal.
Tambahkan kotak “Batas topik”: hanya informasi terkait BBLSDM/Komdigi; pertanyaan umum yang tidak relevan ditolak.

SLIDE 8 — FITUR UTAMA
Gunakan grid ikon 2×4:
- Chat streaming dan percakapan lanjutan
- Sitasi sumber
- Analisis gambar PNG/JPEG/WebP
- Dikte dan percakapan suara
- Riwayat per akun
- Login dan registrasi dengan undangan
- Pengaturan profil/sandi
- Administrasi dokumen dan pegawai
Tulis satu baris pendek untuk setiap fitur.

SLIDE 9 — ARSITEKTUR SISTEM
Buat diagram horizontal:
Pegawai/Admin → React + Vite → FastAPI → Guardrail → RAG lokal → SQLite + Ollama
Tambahkan cabang dari frontend ke Web Speech API perangkat.
Label teknologi:
- Frontend: React 19, Vite 8, Tailwind 4
- Backend: FastAPI, SQLAlchemy, SSE
- AI: Gemma 3 1B teks, Gemma 3 4B gambar
- Embedding: EmbeddingGemma
- Database: SQLite
Catatan kecil: komponen inti berjalan lokal tanpa API key AI berbayar.

SLIDE 10 — CARA KERJA RAG
Visual berupa enam langkah bernomor:
1. Verifikasi sesi, role, input, dan file.
2. Guardrail memeriksa ruang lingkup.
3. Pertanyaan diubah menjadi embedding.
4. Sistem mencari potongan dokumen yang relevan dan boleh diakses.
5. Model menyusun jawaban hanya dari konteks.
6. Jawaban dikirim streaming, disimpan, dan disertai sitasi.
Tekankan bahwa jika skor bukti lemah, sistem tidak meminta model menebak.

SLIDE 11 — SUMBER DATA DAN KNOWLEDGE BASE
Isi:
- 16 dokumen resmi aktif / 90 potongan per 6 Agustus 2026.
- Sumber: profil, tugas/fungsi, struktur, regulasi, standar layanan 2026, SKM, laporan kinerja/tahunan 2025, dan informasi pelatihan.
- Kelas akses: public dan internal.
- Data yang masih dibutuhkan: direktori pegawai resmi, data keuangan yang disetujui, SOP aktif, FAQ nyata pegawai.
Visual: tumpukan dokumen dengan dua badge “public” dan “internal”.

SLIDE 12 — KEAMANAN DAN PRIVASI
Isi singkat:
- Sandi di-hash bcrypt; sesi memakai cookie HttpOnly.
- Registrasi hanya melalui kode undangan sekali pakai yang terikat email dan kedaluwarsa.
- Role admin dan employee; akun dapat dinonaktifkan dan sesi dapat dicabut.
- Pembatasan login, validasi file/ukuran, CORS/host allowlist, dan audit log.
- NIK, rekening, password, token, data kesehatan, serta dokumen rahasia tidak boleh diindeks.
Visual: perisai dengan lima lapis kontrol, tanpa ilustrasi gembok neon.

SLIDE 13 — DESAIN ANTARMUKA DAN AKSESIBILITAS
Isi:
- UI khas BBLSDM dengan logo dan warna institusi.
- Sidebar dapat diciutkan; drawer responsif pada mobile.
- Dikte dibedakan dari percakapan suara dua arah.
- Target sentuh mobile, fokus keyboard, safe-area, dan kontras diarahkan ke WCAG AA.
Sediakan tiga bingkai screenshot: desktop chat, sidebar ciut, dan mobile. Beri label “GANTI DENGAN SCREENSHOT APLIKASI”.

SLIDE 14 — PROSES PENGEMBANGAN
Buat timeline iteratif:
1. Analisis kebutuhan dan ruang lingkup.
2. Desain arsitektur serta database.
3. Implementasi frontend/backend.
4. Ingest sumber resmi dan penyusunan guardrail.
5. Pengujian fungsi, keamanan, responsif, dan evaluasi jawaban.
6. Penyempurnaan UI/UX dan dokumentasi.
Speaker notes harus menjelaskan bahwa pengembangan dilakukan bertahap berdasarkan temuan pengujian, bukan langsung sekali jadi.

SLIDE 15 — PENGUJIAN DAN HASIL
Tampilkan hasil yang benar-benar tersedia:
- 24 pengujian backend lulus pada rangkaian pengujian proyek.
- 4 skenario end-to-end frontend lulus: chat/admin, registrasi/pengaturan/sandi, responsif, serta suara/dikte.
- Production build frontend berhasil.
- NPM audit terakhir: 0 kerentanan pada dependensi frontend.
- Respons memakai streaming agar jawaban mulai terlihat sebelum selesai seluruhnya.
Jangan mengklaim target akurasi 80% sudah tercapai oleh pengguna nyata. Tulis sebagai target evaluasi sebelum produksi.

SLIDE 16 — HASIL, KETERBATASAN, DAN RISIKO
Buat tiga kolom:
Hasil:
- MVP lokal gratis telah berjalan.
- Fitur inti dan pembatasan akses tersedia.
Keterbatasan:
- Kecepatan tergantung spesifikasi perangkat.
- PDF scan belum memiliki OCR.
- Speech recognition bergantung browser/vendor perangkat.
Risiko/mitigasi:
- Data usang → sumber bertanggal dan reindeks.
- Jawaban keliru → sitasi dan verifikasi dokumen.
- Data sensitif → klasifikasi, persetujuan admin, dan larangan ingest.

SLIDE 17 — RENCANA PENGEMBANGAN
Urutkan berdasarkan prioritas:
1. Persetujuan pimpinan dan penunjukan admin data.
2. Direktori pegawai resmi dan dokumen internal yang telah dibersihkan.
3. Uji dengan minimal 3 pegawai dan 1 admin serta 20–30 pertanyaan nyata.
4. HTTPS intranet, backup, dan simulasi pemulihan.
5. OCR dokumen scan, STT lokal, dashboard pertanyaan tak terjawab.
6. PostgreSQL + pgvector hanya jika skala dokumen/pengguna meningkat.
Visual: roadmap “Siap uji → Siap intranet → Pengembangan lanjutan”.

SLIDE 18 — DEMO WEB DAN PENUTUP
Judul: “Demo DigiAsisten — Tanya KOMI”
Isi demo berupa checklist besar:
- Masuk sebagai pegawai.
- Tanya informasi BBLSDM dan buka sitasinya.
- Uji pertanyaan di luar lingkup.
- Lampirkan gambar dan minta analisis.
- Tunjukkan perbedaan dikte dan percakapan suara.
- Masuk sebagai admin untuk menunjukkan dokumen dan akun pegawai.
Tambahkan kesimpulan satu kalimat: “DigiAsisten membantu pencarian informasi kantor menjadi lebih cepat, terarah, dan dapat diperiksa sumbernya, dengan AI lokal tanpa biaya API.”
Tambahkan teks “Terima kasih — Tanya Jawab”.

SPEAKER NOTES DAN NASKAH DEMO
Setelah membuat desain, sertakan speaker notes pada semua slide. Pada slide terakhir, gunakan naskah demo ini:
1. “Saya masuk menggunakan akun pegawai untuk menunjukkan bahwa portal tidak terbuka untuk publik.”
2. Tanyakan: “Siapa Kepala BBLSDM Komdigi Medan berdasarkan sumber terbaru?” lalu buka sitasi dan tekankan tanggal sumber.
3. Tanyakan: “Berapa jumlah pegawai berdasarkan Laporan Kinerja 2025?” Jelaskan bahwa jawaban harus menyebut 47 pegawai per 31 Desember 2025, bukan menganggapnya data hari ini.
4. Tanyakan: “Apa rumus luas lingkaran?” Tunjukkan bahwa KOMI menolak karena di luar ruang lingkup.
5. Unggah gambar logo/kantor yang tidak memuat data pribadi, lalu tanyakan “Gambar apa ini?”
6. Klik mikrofon dikte dan jelaskan bahwa hasilnya hanya masuk ke kotak pesan. Setelah itu klik tombol gelombang untuk membuka percakapan suara dua arah.
7. Jika waktu cukup, masuk sebagai admin dan tunjukkan tab dokumen, akun pegawai, undangan, dan audit log tanpa menampilkan password atau kode rahasia.
8. Tutup dengan kalimat: “Sistem ini bukan pengganti dokumen resmi; nilai utamanya adalah mempercepat penemuan informasi sambil tetap memperlihatkan sumber.”

ATURAN DEMO AMAN
- Jangan menampilkan file .env, password, token, kode undangan aktif, NIK, rekening, atau dokumen internal sensitif.
- Siapkan akun demo dan data non-sensitif sebelum presentasi.
- Tutup DevTools dan notifikasi pribadi.
- Siapkan screenshot/video cadangan jika Ollama atau mikrofon tidak merespons.
- Buka aplikasi, backend, dan model minimal 10 menit sebelum presentasi agar model sudah warm-up.

OUTPUT YANG SAYA MINTA
1. Buat desain presentasi langsung di Canva, 18 slide, rasio 16:9.
2. Tampilkan tautan/editable design Canva.
3. Sertakan speaker notes lengkap.
4. Setelah desain selesai, berikan ringkasan durasi per slide.
5. Jangan mengganti fakta teknis atau menambah klaim yang tidak ada pada prompt.
```

---

## Pembagian waktu yang disarankan

| Bagian | Slide | Durasi |
|---|---:|---:|
| Pembukaan dan masalah | 1–4 | 2,5 menit |
| Solusi dan fitur | 5–8 | 3 menit |
| Arsitektur, RAG, data, keamanan | 9–12 | 4 menit |
| UI, proses, pengujian | 13–15 | 2,5 menit |
| Keterbatasan dan roadmap | 16–17 | 2 menit |
| Penutup | 18 | 1 menit |
| Demo langsung | Setelah slide 18 | 4–6 menit |

## Checklist sebelum presentasi

- Ganti semua teks `[ISI ...]` dan placeholder logo/screenshot.
- Ekspor salinan presentasi ke PPTX dan PDF sebagai cadangan.
- Gunakan akun demo, bukan akun yang menyimpan data sensitif.
- Jalankan `ollama list`, backend, dan frontend sebelum masuk ruangan.
- Uji mikrofon, speaker, koneksi proyektor, dan resolusi 16:9.
- Simpan screenshot/video demo di laptop apabila demo langsung bermasalah.
- Jangan menjanjikan data pegawai/keuangan terkini sebelum dokumen resminya disetujui dan dimasukkan.
