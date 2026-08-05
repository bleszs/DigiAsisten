# Keamanan DigiAsisten

## Sebelum Produksi

- Jalankan di jaringan kantor yang dikelola; jangan membuka port database atau Ollama ke internet.
- Gunakan reverse proxy HTTPS, set `ENVIRONMENT=production` dan `COOKIE_SECURE=true`.
- Ganti password awal setiap pengguna dan nonaktifkan akun yang tidak dipakai.
- Bagikan kode undangan hanya kepada pemilik email; cabut undangan bila salah alamat atau tidak lagi diperlukan.
- Batasi admin maksimal pada petugas yang ditunjuk.
- Backup database dan dokumen ke media terenkripsi; uji proses pemulihan.
- Patch Windows, Python, npm, Ollama, dan dependensi secara berkala.

## Prosedur Dokumen

1. Pemilik data menetapkan kelas public/internal/dilarang.
2. Admin menghapus kolom sensitif sebelum upload.
3. Admin mencatat periode, pemilik, dan status final.
4. Pegawai menguji beberapa pertanyaan dan sitasi.
5. Versi lama dinonaktifkan ketika pengganti berlaku.

## Respons Insiden

Jika data yang salah/sensitif masuk: nonaktifkan dokumen di admin, hentikan akses aplikasi bila perlu, ganti secret/password yang mungkin terpapar, simpan bukti kejadian, beri tahu pemilik data, lalu pulihkan dari backup bersih. Jangan mengandalkan jawaban model untuk memastikan data telah hilang.

## Batas Keamanan Saat Ini

- Audit log mencatat login, pencabutan sesi, perubahan akun/undangan, serta perubahan dokumen; log tidak menyimpan sandi, token, secret, atau kode undangan.
- Reset password dilakukan admin.
- SQLite cocok untuk satu server kantor kecil, bukan deployment multi-server.
- Konfirmasi "tidak sensitif" adalah kontrol manusia; pemeriksaan DLP otomatis belum tersedia.
- Input mikrofon memakai Web Speech API. Tergantung browser/sistem operasi, audio dapat diproses oleh layanan vendor; jangan mendikte data sensitif, nonaktifkan mikrofon bila kebijakan kantor melarangnya, atau ganti dengan STT lokal.

## Registrasi Pegawai

- Tidak ada registrasi bebas. Admin harus membuat undangan untuk email pegawai terlebih dahulu.
- Kode disimpan sebagai hash, hanya ditampilkan sekali, kedaluwarsa 48 jam, dan tidak dapat digunakan ulang.
- Pegawai menetapkan kata sandinya sendiri; admin tidak perlu menerima atau mengirim kata sandi sementara.

## Sesi dan Akses Web

- Token sesi memiliki versi akun. Perubahan/reset kata sandi, penonaktifan akun, dan tombol keluar semua perangkat langsung membatalkan token lama.
- Request perubahan data lintas-origin diblokir. CSP, anti-frame, no-sniff, referrer policy, dan no-store diterapkan oleh backend.
- Pada produksi, gunakan satu origin HTTPS sesuai `deploy/Caddyfile.example`, set `COOKIE_SECURE=true`, dan jangan membuka backend port 8000 ke jaringan.
