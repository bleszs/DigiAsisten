# PRD — DigiAsisten / KOMI

**Produk:** DigiAsisten BBLSDM Komdigi Medan  
**Bot:** KOMI (Komdigi Intelligence)  
**Status:** MVP lokal gratis telah diimplementasikan, 5 Agustus 2026

## Masalah dan Solusi

Informasi BBLSDM tersebar di situs, regulasi, PDF laporan, SOP, dan pengetahuan pegawai. DigiAsisten menyatukannya dalam chat RAG: pertanyaan dicari ke knowledge base, model lokal menyusun jawaban, lalu sumber ditampilkan. Model tidak boleh menjawab fakta kantor dari ingatan umum.

## Fitur MVP

- Chat streaming cepat dengan riwayat percakapan per akun.
- KOMI memahami percakapan lanjutan, bukan hanya satu pertanyaan lepas.
- Sitasi dokumen dan jawaban deterministik saat data tidak ditemukan.
- Batas topik: salam dibalas; pertanyaan di luar urusan BBLSDM/Komdigi ditolak singkat.
- Analisis gambar kantor/dokumen melalui model vision lokal; tidak melakukan identifikasi wajah.
- Input suara melalui browser dan pembacaan jawaban melalui suara perangkat tanpa layanan berbayar.
- Wake phrase "Halo KOMI" dan "Tanya KOMI".
- Login khusus pegawai, registrasi dengan undangan admin sekali pakai, sesi pada cookie HttpOnly, role `employee` dan `admin`.
- Pengaturan mandiri untuk nama tampilan dan kata sandi; email tetap dikelola admin.
- Admin dapat mengelola undangan/akun pegawai serta upload PDF, DOCX, XLSX, CSV, TXT, MD, atau URL resmi.
- Klasifikasi dokumen `public` dan `internal`; dokumen internal hanya untuk akun kantor.
- SQLite lokal, Ollama lokal, Gemma 3 1B untuk teks, Gemma 3 4B untuk gambar, dan EmbeddingGemma: tanpa biaya API.

## Contoh Pertanyaan Dalam Ruang Lingkup

- Siapa Kepala BBLSDM Komdigi Medan berdasarkan sumber terbaru?
- Apa tugas, fungsi, struktur, wilayah kerja, dan kontak balai?
- Berapa realisasi atau pagu keuangan berdasarkan laporan yang tersedia?
- Berapa jumlah pegawai pada tanggal laporan?
- Apa layanan, standar pelayanan, pelatihan, kegiatan, dan capaian kinerja?
- Ringkas dokumen atau jelaskan isi gambar yang saya lampirkan.

Pertanyaan seperti "apa rumus lingkaran?" ditolak karena tidak berkaitan dengan layanan dan pekerjaan BBLSDM. Pertanyaan tentang data yang belum ada dijawab sebagai tidak ditemukan.

## Aturan Data

| Kelas | Contoh | Kebijakan |
|---|---|---|
| Public | regulasi, profil, laporan publik, berita | boleh diindeks |
| Internal | SOP, direktori kerja, keuangan internal yang disetujui | hanya admin yang mengunggah; dapat dibaca akun pegawai |
| Sensitif | password, NIK, rekening, data peserta, dokumen rahasia | dilarang masuk knowledge base |

Nama, jabatan, dan unit kerja pegawai dapat dimasukkan hanya jika diperlukan untuk direktori kedinasan dan disetujui pimpinan/pengelola data. Jangan masukkan data pribadi berlebih.

## Kriteria Sukses

- Minimal 80% pertanyaan golden set dijawab benar.
- 100% jawaban faktual yang ditemukan menampilkan sumber.
- Minimal 90% soal jebakan/tanpa bukti ditolak atau dijawab tidak ditemukan.
- Respons mulai tampil melalui streaming tanpa menunggu jawaban penuh.
- Uji oleh minimal 3 pegawai dan 1 admin sebelum produksi.

## Batasan MVP

- Performa model bergantung CPU/GPU/RAM komputer kantor.
- PDF hasil scan belum memakai OCR; unggah versi digital atau gambar halaman yang ingin dianalisis.
- Speech recognition bergantung dukungan browser; speech synthesis memakai suara OS/browser.
- Sistem bukan sumber keputusan hukum/keuangan final; pengguna tetap memeriksa dokumen asal.
