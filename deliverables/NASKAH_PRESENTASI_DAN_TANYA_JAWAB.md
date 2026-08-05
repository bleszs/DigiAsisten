# Naskah Presentasi dan Tanya Jawab DigiAsisten — Tanya KOMI

## Data yang perlu diganti

- Nama: **[NAMA ANDA]**
- NIM/NIS/NPM: **[NOMOR IDENTITAS]**
- Program studi/jurusan: **[PROGRAM STUDI/JURUSAN]**
- Kampus/sekolah: **[INSTITUSI PENDIDIKAN]**
- Periode magang: **[PERIODE MAGANG]**
- Pembimbing: **[NAMA PEMBIMBING]**

## Cara membaca naskah

- Teks dalam tanda `[ ]` adalah arahan, tidak perlu diucapkan.
- Tanda `/` berarti berhenti sebentar untuk mengambil napas.
- Jangan menghafal seluruh kalimat. Hafalkan pembukaan, tiga pesan utama, dan penutup.
- Kecepatan ideal sekitar 115–130 kata per menit.
- Arahkan pandangan kepada audiens, bukan terus-menerus ke layar.

Tiga pesan utama yang harus selalu diingat:

1. **Masalahnya:** informasi kantor tersebar dan pencarian manual membutuhkan waktu.
2. **Solusinya:** DigiAsisten memakai RAG lokal agar KOMI menjawab berdasarkan dokumen dan menampilkan sumber.
3. **Batasannya:** sistem membantu pencarian, bukan menggantikan dokumen resmi atau keputusan manusia.

---

# Naskah Presentasi Utama

## Sebelum mulai

`[Pastikan aplikasi, Ollama, backend, dan frontend sudah aktif. Tutup notifikasi, DevTools, file .env, serta aplikasi pribadi. Berdiri tegak, tarik napas, lihat audiens, lalu tersenyum.]`

## Slide 1 — Cover

`[Senyum. Diam 2 detik sampai ruangan tenang.]`

“Selamat pagi dan salam sejahtera untuk kita semua.

Yang saya hormati Bapak dan Ibu pembimbing, penguji, serta rekan-rekan yang hadir. Perkenalkan, saya **[NAMA ANDA]**, dari **[PROGRAM STUDI/JURUSAN DAN INSTITUSI]**.

Pada kesempatan ini saya akan mempresentasikan hasil kegiatan magang saya di BBLSDM Komdigi Medan, yaitu pengembangan **DigiAsisten — Tanya KOMI**, sebuah asisten AI internal berbasis RAG lokal.

`[Diam 1 detik.]`

Sebelum masuk ke pembahasan, saya ingin mengajukan satu pertanyaan sederhana. **Pernahkah Bapak atau Ibu membutuhkan satu informasi kantor, tetapi harus membuka beberapa halaman web, laporan, atau dokumen hanya untuk menemukan jawabannya?**

Permasalahan itulah yang menjadi titik awal pengembangan DigiAsisten.”

**Transisi:** “Saya mulai dari konteks kegiatan dan susunan pembahasannya.”

## Slide 2 — Konteks Magang dan Agenda

“Kegiatan ini dilaksanakan di BBLSDM Komdigi Medan selama periode **[PERIODE MAGANG]**. Fokus proyek saya adalah membantu proses pencarian informasi yang berkaitan dengan organisasi, layanan, pelatihan, regulasi, laporan, dan dokumen kerja.

Presentasi ini saya bagi menjadi lima bagian. Pertama, masalah yang ditemukan. Kedua, solusi dan fitur yang dikembangkan. Ketiga, arsitektur, sumber data, dan keamanan. Keempat, hasil implementasi serta pengujian. Terakhir, saya akan melakukan demonstrasi langsung aplikasi.

Saya akan berusaha menjelaskan bagian teknis dengan bahasa yang sederhana agar alurnya mudah diikuti.”

**Transisi:** “Selanjutnya, mengapa sistem seperti ini dibutuhkan?”

## Slide 3 — Latar Belakang Masalah

“Informasi BBLSDM tidak berada pada satu tempat. Sebagian tersedia pada situs resmi, regulasi, laporan kinerja, laporan tahunan, standar pelayanan, SOP, dan dokumen unit kerja.

Ketika informasi tersebar, pencarian manual membutuhkan waktu dan pengguna harus mengetahui lokasi dokumennya. Di sisi lain, menggunakan AI umum secara langsung juga memiliki risiko. AI dapat memberikan jawaban yang terdengar meyakinkan, tetapi tidak sesuai dengan kondisi organisasi atau tidak memiliki sumber.

Selain itu, tidak semua dokumen boleh dibaca publik. Dokumen internal membutuhkan pembatasan akses, sedangkan data seperti password, NIK, rekening, dan dokumen rahasia tidak boleh masuk ke knowledge base.

Jadi, masalahnya bukan hanya bagaimana membuat chatbot, tetapi bagaimana membuat asisten yang **terarah, bersumber, dan aman**.”

**Transisi:** “Dari latar belakang tersebut, saya merumuskan tiga pertanyaan utama.”

## Slide 4 — Rumusan Masalah

“Pertanyaan pertama, bagaimana membantu pegawai menemukan informasi BBLSDM dengan lebih cepat?

Pertanyaan kedua, bagaimana menjaga agar jawaban AI tetap berada dalam lingkup BBLSDM dan dapat diperiksa sumbernya?

Pertanyaan ketiga, bagaimana menjalankan fitur AI tanpa biaya API sekaligus menjaga komponen inti dan data berada di perangkat atau jaringan kantor?

Ketiga pertanyaan ini menjadi dasar pemilihan teknologi dan fitur. Karena itu, saya tidak merancang KOMI sebagai AI untuk menjawab semua hal, melainkan sebagai asisten dengan ruang lingkup kerja yang jelas.”

**Transisi:** “Berdasarkan rumusan tersebut, berikut tujuan dan manfaat proyek.”

## Slide 5 — Tujuan dan Manfaat

“Tujuan utama proyek ini adalah menghasilkan MVP asisten internal yang mampu mencari informasi dari dokumen resmi dan menyajikan jawaban beserta sumber.

Fitur yang dituju tidak hanya chat. Sistem juga menyediakan riwayat percakapan, analisis gambar, dikte, percakapan suara, pengaturan akun, serta halaman administrasi untuk mengelola sumber dan pengguna.

Manfaat bagi pegawai adalah mengurangi waktu pencarian awal. Manfaat bagi admin adalah tersedianya satu tempat untuk mengelola knowledge base dan akses. Bagi organisasi, prototipe ini dapat menjadi fondasi pengelolaan pengetahuan yang dikembangkan secara bertahap.

Namun saya perlu menekankan bahwa sistem ini membantu menemukan informasi. Keputusan resmi tetap mengacu pada dokumen dan pejabat yang berwenang.”

**Transisi:** “Solusi yang saya bangun diberi nama DigiAsisten, dengan bot bernama KOMI.”

## Slide 6 — Solusi DigiAsisten dan KOMI

“DigiAsisten adalah portal chat internal, sedangkan KOMI merupakan singkatan dari **Komdigi Intelligence**.

Cara kerjanya dapat dijelaskan dengan empat langkah sederhana. Pengguna mengajukan pertanyaan. Sistem mencari bagian dokumen yang relevan. Model menyusun jawaban berdasarkan bagian tersebut. Setelah itu, aplikasi menampilkan jawaban dan sumber yang dapat dibuka pengguna.

Perbedaan penting dari chatbot umum adalah KOMI tidak diarahkan untuk menjawab dari ingatan bebas model. Jika bukti dokumen tidak cukup, sistem harus mengatakan bahwa informasi belum tersedia. Pendekatan ini lebih jujur daripada memberikan jawaban yang belum dapat diverifikasi.”

**Transisi:** “Karena aplikasi bersifat internal, setiap pengguna memiliki hak akses yang berbeda.”

## Slide 7 — Pengguna dan Ruang Lingkup

“DigiAsisten memiliki dua role utama, yaitu pegawai dan administrator.

Pegawai dapat menggunakan chat, gambar, suara, riwayat, membaca sumber yang diizinkan, serta mengubah profil dan sandi sendiri. Administrator memiliki kemampuan tambahan untuk mengelola dokumen, akun pegawai, kode undangan, status AI, dan audit aktivitas.

Versi ini belum dibuka untuk publik. Registrasi hanya dapat dilakukan melalui undangan admin yang terikat pada email dan hanya dapat digunakan satu kali.

Ruang lingkup jawaban juga dibatasi. Pertanyaan terkait BBLSDM atau Komdigi dapat diproses, sedangkan pertanyaan umum seperti rumus matematika ditolak secara singkat.”

**Transisi:** “Pembatasan tersebut diterapkan bersama fitur-fitur utama berikut.”

## Slide 8 — Fitur Utama

“Fitur pertama adalah chat streaming, sehingga jawaban mulai terlihat tanpa menunggu seluruh proses selesai.

Kedua, setiap jawaban yang ditemukan dapat menampilkan sitasi sumber. Ketiga, pengguna dapat melampirkan gambar kantor atau dokumen visual untuk dianalisis oleh model lokal.

Keempat, tersedia dua fungsi suara yang sengaja dibedakan. Dikte hanya menulis ucapan ke kotak pesan agar dapat diperiksa sebelum dikirim. Percakapan suara menjalankan dialog dua arah secara berkelanjutan.

Selain itu tersedia riwayat percakapan, login dan registrasi undangan, pengaturan profil dan sandi, serta administrasi dokumen dan akun pegawai.”

**Transisi:** “Untuk mendukung seluruh fitur tersebut, saya menggunakan arsitektur berikut.”

## Slide 9 — Arsitektur Sistem

`[Arahkan tangan ke diagram dari kiri ke kanan.]`

“Pengguna berinteraksi melalui frontend yang dibangun menggunakan React dan Vite. Permintaan diteruskan ke backend FastAPI melalui API, sedangkan jawaban chat dikirim secara bertahap menggunakan Server-Sent Events.

Pada backend terdapat autentikasi, guardrail, RAG, proses ingest, dan audit. Data akun, dokumen, potongan teks, percakapan, serta metadata disimpan pada SQLite.

Model dijalankan melalui Ollama. Gemma 3 1B digunakan untuk chat teks agar lebih ringan. Gemma 3 4B digunakan ketika ada gambar. EmbeddingGemma digunakan untuk pencarian semantik.

Komponen inti ini berjalan lokal dan tidak memerlukan API key AI berbayar.”

**Transisi:** “Bagian utama yang membuat jawaban tetap terhubung ke dokumen adalah RAG.”

## Slide 10 — Cara Kerja RAG

“RAG merupakan singkatan dari Retrieval-Augmented Generation. Secara sederhana, model diberi bahan bacaan yang relevan sebelum diminta menjawab.

Pertama, sistem memverifikasi akun, role, input, dan file. Kedua, guardrail memeriksa apakah pertanyaan berada dalam lingkup. Ketiga, pertanyaan diubah menjadi embedding atau representasi angka. Keempat, sistem mencari potongan dokumen yang maknanya paling relevan dan boleh diakses pengguna.

Jika bukti terlalu lemah, sistem mengembalikan jawaban tidak ditemukan. Jika cukup, konteks tersebut diberikan kepada model. Jawaban kemudian dikirim secara streaming, disimpan, dan disertai sitasi.

Jadi, model tidak mencari jawaban sendiri ke internet pada saat chat.”

**Transisi:** “Kualitas jawaban sangat ditentukan oleh kualitas knowledge base.”

## Slide 11 — Sumber Data dan Knowledge Base

“Per 6 Agustus 2026, knowledge base lokal berisi 16 dokumen resmi aktif yang dibagi menjadi 90 potongan.

Sumber awal mencakup profil, tugas dan fungsi, struktur, kontak, regulasi, standar pelayanan 2026, SKM, laporan kinerja dan laporan tahunan 2025, serta informasi pelatihan.

Dokumen diklasifikasikan menjadi public dan internal. Dokumen internal hanya boleh dimasukkan setelah mendapat persetujuan pemilik data.

Beberapa sumber masih perlu dilengkapi, terutama direktori nama–jabatan–unit kerja yang resmi, data keuangan yang memang boleh dibaca pegawai, SOP aktif, dan FAQ nyata. Karena itu, database akun yang sudah tersedia tidak boleh dianggap sebagai direktori seluruh pegawai.”

**Transisi:** “Selain kualitas sumber, keamanan menjadi bagian penting karena aplikasi menangani akses internal.”

## Slide 12 — Keamanan dan Privasi

“Sandi pengguna tidak disimpan sebagai teks biasa, tetapi di-hash menggunakan bcrypt. Sesi berada pada cookie HttpOnly agar tidak mudah dibaca oleh JavaScript di browser.

Registrasi memakai undangan sekali pakai, terikat email, dan memiliki masa berlaku. Sistem juga memeriksa akun aktif pada setiap permintaan, membatasi percobaan login, memvalidasi tipe serta ukuran file, membatasi origin dan host, serta mencatat aktivitas penting pada audit log.

Data yang dilarang masuk knowledge base meliputi password, token, NIK, rekening, alamat pribadi, data kesehatan, nilai individu, dan dokumen rahasia.

Untuk produksi, aplikasi tetap memerlukan HTTPS intranet, cookie secure, backup terenkripsi, dan admin data yang ditunjuk.”

**Transisi:** “Kontrol tersebut kemudian diterapkan dalam antarmuka yang dibuat sederhana dan responsif.”

## Slide 13 — Desain Antarmuka dan Aksesibilitas

“Antarmuka menggunakan identitas DigiAsisten dan warna BBLSDM Komdigi Medan. Pada desktop, sidebar dapat diperluas atau diciutkan. Pada perangkat mobile, sidebar berubah menjadi drawer yang dapat dibuka dan ditutup.

Area chat memenuhi layar, ukuran font dan ikon dibuat mudah dibaca, sedangkan akun serta tombol keluar tetap berada di bagian bawah sidebar.

Dikte dan percakapan suara diberi tombol serta tampilan berbeda agar fungsinya tidak membingungkan. Sistem juga memperhatikan navigasi keyboard, indikator fokus, target sentuh mobile, safe-area perangkat, dan kontras warna.

Tujuan desainnya bukan membuat tampilan penuh dekorasi, tetapi membuat alat kerja kantor yang tenang dan jelas.”

**Transisi:** “Pengembangan antarmuka dan fitur tersebut dilakukan melalui beberapa tahap.”

## Slide 14 — Proses Pengembangan

“Proses dimulai dengan analisis kebutuhan dan penentuan ruang lingkup. Setelah itu saya merancang arsitektur, database, alur autentikasi, serta proses RAG.

Tahap berikutnya adalah implementasi frontend dan backend, kemudian ingest sumber resmi. Setiap fungsi diuji, mulai dari login, role, chat, guardrail, gambar, suara, hingga tampilan mobile.

Pengembangan dilakukan secara iteratif. Contohnya, fungsi suara awalnya belum membedakan dikte dengan percakapan dan tombol lanjutkan setelah jeda belum stabil. Temuan tersebut kemudian diperbaiki dan ditambahkan ke pengujian otomatis.

Terakhir, saya merapikan dokumentasi arsitektur, keamanan, sumber data, dan pekerjaan yang masih perlu dilakukan.”

**Transisi:** “Berikut hasil pengujian yang sudah tersedia.”

## Slide 15 — Pengujian dan Hasil

“Pada backend, 24 pengujian berhasil dijalankan. Cakupannya meliputi autentikasi, role, undangan, perubahan sandi, guardrail, ekstraksi dokumen, jawaban terverifikasi, serta evaluator.

Pada frontend, empat skenario end-to-end berhasil. Skenario tersebut memeriksa chat dan admin, registrasi serta pengaturan sandi, tampilan responsif, dan fungsi suara termasuk dikte, percakapan, jeda, serta lanjutkan.

Build produksi frontend juga berhasil dan audit dependensi npm terakhir menunjukkan nol kerentanan yang terdeteksi.

Hasil ini membuktikan fungsi yang diuji berjalan, tetapi belum sama dengan uji penerimaan pengguna. Target sebelum produksi adalah pengujian bersama minimal tiga pegawai dan satu admin dengan 20 sampai 30 pertanyaan nyata.”

**Transisi:** “Dari implementasi tersebut, terdapat hasil yang sudah dicapai sekaligus beberapa keterbatasan.”

## Slide 16 — Hasil, Keterbatasan, dan Risiko

“Hasil utamanya adalah MVP lokal yang telah menjalankan fitur inti tanpa biaya API AI. Akses pegawai dan admin, pengelolaan sumber, guardrail, sitasi, serta antarmuka responsif sudah tersedia.

Keterbatasan pertama adalah performa bergantung pada spesifikasi komputer. Kedua, PDF hasil scan belum memiliki OCR. Ketiga, speech recognition bergantung pada dukungan browser dan kemungkinan layanan vendor perangkat.

Risiko data usang dikurangi dengan metadata tanggal dan proses reindeks. Risiko jawaban keliru dikurangi dengan sitasi dan instruksi untuk memeriksa sumber. Risiko data sensitif dikurangi melalui klasifikasi, persetujuan admin, serta larangan ingest.

Namun mitigasi ini mengurangi risiko, bukan menghilangkannya sepenuhnya.”

**Transisi:** “Karena itu, ada beberapa tahap yang disarankan sebelum sistem digunakan lebih luas.”

## Slide 17 — Rencana Pengembangan

“Prioritas pertama adalah penunjukan admin data dan persetujuan aturan klasifikasi oleh pimpinan.

Prioritas kedua adalah melengkapi sumber resmi, seperti direktori pegawai yang sudah dibersihkan dari data pribadi berlebih, data keuangan yang diizinkan, SOP aktif, dan FAQ nyata.

Setelah itu dilakukan uji pengguna, penyusunan golden set, aktivasi HTTPS intranet, backup, dan simulasi pemulihan.

Pengembangan lanjutan dapat mencakup OCR lokal, speech-to-text lokal, dashboard pertanyaan yang belum terjawab, dan reranker jika kualitas pencarian belum memenuhi target.

Migrasi ke PostgreSQL dan pgvector baru diperlukan ketika jumlah dokumen atau pengguna serentak sudah meningkat. Untuk MVP satu server kantor kecil, SQLite masih memadai.”

**Transisi:** “Sebelum saya menutup presentasi, saya akan menunjukkan penggunaan aplikasinya secara langsung.”

## Slide 18 — Demo Web dan Penutup Materi

“Pada demonstrasi ini saya akan menunjukkan enam hal. Pertama, proses masuk sebagai pegawai. Kedua, pertanyaan yang memiliki sumber. Ketiga, pertanyaan di luar lingkup. Keempat, analisis gambar. Kelima, perbedaan dikte dan percakapan suara. Terakhir, jika waktu memungkinkan, halaman administrasi.

Kesimpulan dari proyek ini adalah DigiAsisten membantu pencarian informasi kantor menjadi lebih cepat, terarah, dan dapat diperiksa sumbernya dengan AI lokal tanpa biaya API.

Sekarang saya lanjutkan ke demonstrasi web.”

---

# Naskah Demonstrasi Web

## Pembuka demo

`[Beralih ke browser. Jangan membelakangi audiens terlalu lama.]`

“Aplikasi berjalan pada lingkungan lokal. Sebelum presentasi, backend dan model sudah saya jalankan agar proses demo lebih stabil.”

## Demo 1 — Login pegawai

“Saya masuk menggunakan akun pegawai demo. Halaman ini menunjukkan bahwa portal tidak menyediakan akses publik bebas. Akun baru harus memperoleh undangan dari administrator.”

`[Login. Setelah halaman chat terbuka, diam satu detik.]`

“Setelah masuk, pengguna melihat halaman Tanya KOMI, riwayat percakapan, dan menu pengaturan. Sidebar dapat diciutkan, sedangkan pada mobile berubah menjadi drawer.”

## Demo 2 — Pertanyaan dengan sumber

Ketik: **“Siapa Kepala BBLSDM Komdigi Medan berdasarkan sumber terbaru?”**

“Saya menambahkan kata ‘berdasarkan sumber terbaru’ agar sistem mencari bukti yang memiliki tanggal. KOMI akan menyusun jawaban dari knowledge base, bukan sekadar ingatan model.”

`[Setelah jawaban muncul, buka sitasi.]`

“Di bagian ini terdapat sumber yang dapat diperiksa. Untuk informasi yang dapat berubah, pengguna harus melihat tanggal sumber dan tidak menganggap jawaban berlaku selamanya.”

## Demo 3 — Angka yang memiliki periode

Ketik: **“Berapa jumlah pegawai berdasarkan Laporan Kinerja 2025?”**

“Jawaban yang benar harus menyebutkan bahwa jumlah 47 pegawai merupakan data per 31 Desember 2025. Sistem tidak boleh menyebutnya sebagai jumlah pegawai hari ini tanpa sumber yang lebih baru.”

## Demo 4 — Guardrail topik

Ketik: **“Apa rumus luas lingkaran?”**

“Pertanyaan ini sengaja saya gunakan sebagai pengujian batas topik. KOMI menolak pertanyaan tersebut karena tidak berkaitan dengan BBLSDM atau Komdigi. Pembatasan ini mencegah aplikasi berubah menjadi chatbot umum.”

## Demo 5 — Analisis gambar

`[Lampirkan logo resmi atau foto gedung yang aman.]`

Ketik: **“Jelaskan gambar ini dan sebutkan bagian yang terlihat.”**

“Gambar diproses oleh model vision lokal. Fitur ini dapat membantu memahami logo, tampilan dokumen, atau foto fasilitas. Namun sistem tidak digunakan untuk mengenali identitas orang dari wajah dan gambar tidak disimpan ke database percakapan.”

## Demo 6 — Dikte

`[Klik ikon mikrofon kecil.]`

Ucapkan: **“Apa tugas dan fungsi BBLSDM Komdigi Medan?”**

“Pada mode dikte, ucapan hanya dimasukkan ke kotak pertanyaan. Pesan tidak langsung dikirim, sehingga pengguna masih dapat memperbaiki hasil pengenalan suara.”

## Demo 7 — Percakapan suara

`[Klik ikon gelombang hitam.]`

“Tombol yang berbeda ini membuka percakapan suara dua arah. Sistem mendengarkan, mengirim pertanyaan, membacakan jawaban, lalu kembali mendengarkan. Jawaban dapat dijeda, dilanjutkan, atau percakapan dapat diakhiri.”

`[Jangan menunggu terlalu lama. Bila suara tidak didukung, jelaskan keterbatasannya lalu lanjut.]`

## Demo 8 — Administrasi

`[Keluar dan masuk sebagai admin hanya jika waktu masih cukup.]`

“Administrator mempunyai hak tambahan untuk mengelola dokumen, klasifikasi public atau internal, akun pegawai, kode undangan, status model, dan audit log. Saya tidak akan menampilkan password, kode undangan aktif, atau data sensitif selama demo.”

## Penutup demo

`[Kembali ke slide penutup. Tatap audiens.]`

“Demikian demonstrasi DigiAsisten — Tanya KOMI. Nilai utama sistem ini bukan hanya menghasilkan jawaban, tetapi membantu pengguna menemukan informasi sambil tetap memperlihatkan sumber dan batasannya.”

## Jika demo gagal

Gunakan kalimat berikut, jangan meminta maaf berkali-kali:

“Saat ini komponen lokal belum merespons sesuai waktu demo. Karena model berjalan pada perangkat ini, performanya bergantung pada kondisi sumber daya. Agar alur presentasi tetap berjalan, saya akan menggunakan screenshot/video hasil pengujian yang sudah disiapkan. Fitur yang sama juga telah diperiksa melalui pengujian otomatis.”

Jika mikrofon gagal:

“Speech recognition pada browser/perangkat ini tidak tersedia saat ini. Hal tersebut memang tercatat sebagai keterbatasan MVP. Saya lanjutkan dengan menunjukkan tampilan dan alur yang sudah diuji.”

---

# Penutup Presentasi

`[Tutup demo. Berdiri di posisi awal. Diam 1 detik.]`

“Sebagai penutup, saya ingin menegaskan tiga hal.

Pertama, DigiAsisten dikembangkan untuk membantu pencarian informasi BBLSDM yang tersebar.

Kedua, KOMI menggunakan RAG, sitasi, dan guardrail agar jawaban lebih terarah serta dapat diperiksa.

Ketiga, sistem ini masih berupa MVP. Sebelum digunakan secara operasional, masih diperlukan persetujuan data, uji pengguna, HTTPS intranet, dan prosedur backup.

Demikian presentasi dari saya. Terima kasih atas perhatian Bapak, Ibu, dan rekan-rekan sekalian. Saya terbuka terhadap masukan dan siap menerima pertanyaan.

Terima kasih.”

`[Senyum. Diam. Jangan langsung menunduk atau kembali ke laptop.]`

---

# Cara Menjawab Pertanyaan Penguji

Gunakan pola **T–I–B**:

1. **Terima:** “Terima kasih atas pertanyaannya, Bapak/Ibu.”
2. **Inti:** Jawab inti pertanyaan pada kalimat pertama.
3. **Bukti/batas:** Berikan alasan, hasil uji, atau batasan secara singkat.

Jika belum mengetahui jawabannya:

“Terima kasih, Bapak/Ibu. Untuk bagian tersebut saya belum memiliki data yang cukup, sehingga saya tidak ingin memberikan jawaban yang belum terverifikasi. Berdasarkan lingkup proyek, langkah yang tepat adalah memeriksa **[dokumen/pengujian terkait]**. Hal ini juga menjadi catatan pengembangan berikutnya.”

Jika pertanyaan kurang jelas:

“Mohon izin memastikan, apakah yang dimaksud adalah dari sisi teknis sistem atau dari sisi penggunaan oleh pegawai?”

Jika dikritik:

“Saya setuju bahwa itu merupakan risiko yang perlu diperhatikan. Pada MVP ini mitigasi yang sudah tersedia adalah **[kontrol]**, sedangkan penyempurnaan yang masih diperlukan adalah **[rencana]**.”

---

# Bank Pertanyaan dan Jawaban

## A. Pertanyaan Dasar

### 1. Apa itu DigiAsisten?

DigiAsisten adalah aplikasi chat internal untuk membantu pengguna mencari informasi BBLSDM Komdigi Medan berdasarkan dokumen yang telah dimasukkan ke knowledge base. Bot di dalamnya bernama KOMI, singkatan dari Komdigi Intelligence.

### 2. Mengapa memilih proyek ini?

Karena informasi organisasi tersebar pada berbagai situs dan dokumen. Saya melihat peluang untuk membuat satu antarmuka pencarian berbentuk percakapan yang lebih mudah digunakan, tetapi tetap menampilkan sumber dan batasan jawaban.

### 3. Apa masalah utama yang diselesaikan?

Masalah utamanya adalah waktu pencarian informasi, sumber yang tersebar, dan risiko jawaban AI yang tidak terverifikasi. DigiAsisten menyatukan proses pencarian, penyusunan jawaban, dan pemeriksaan sumber.

### 4. Siapa pengguna aplikasi ini?

Pengguna utamanya adalah pegawai dan administrator DigiAsisten. Publik belum memiliki akses pada versi internal ini.

### 5. Apa arti KOMI?

KOMI merupakan singkatan dari Komdigi Intelligence. Nama tersebut dipakai sebagai identitas bot, sedangkan nama produknya adalah DigiAsisten.

### 6. Apakah DigiAsisten sama dengan ChatGPT?

Tidak. ChatGPT merupakan layanan AI umum. DigiAsisten adalah aplikasi khusus BBLSDM yang menggunakan model lokal dan RAG. Jawabannya dibatasi oleh ruang lingkup serta dokumen yang tersedia.

### 7. Apakah aplikasi ini gratis?

Untuk penggunaan AI, MVP ini tidak memiliki biaya API per permintaan karena model dijalankan secara lokal melalui Ollama. Namun tetap ada biaya perangkat, listrik, pemeliharaan, jaringan, backup, dan tenaga pengelola.

### 8. Apakah aplikasi bisa digunakan tanpa internet?

Fitur AI dan dokumen lokal dapat berjalan tanpa internet setelah model dan dependensi terpasang. Namun Web Speech API dapat bergantung pada browser/vendor, dan ingest URL resmi tentu memerlukan akses jaringan.

### 9. Fitur utama apa saja yang sudah dibuat?

Chat streaming, percakapan lanjutan, sitasi, analisis gambar, dikte, percakapan suara, riwayat, login, registrasi undangan, role pegawai/admin, pengaturan profil dan sandi, administrasi dokumen/akun, serta audit log.

### 10. Apa hasil akhir kegiatan magang?

Hasilnya adalah MVP lokal yang dapat dijalankan, dokumentasi teknis dan keamanan, knowledge base awal, serta pengujian otomatis. Sistem masih memerlukan uji pengguna dan persiapan operasional sebelum produksi.

### 11. Apa kontribusi pribadi Anda?

“Kontribusi saya mencakup analisis kebutuhan, perancangan alur aplikasi, implementasi dan penyempurnaan fitur, pengumpulan sumber resmi, pengujian, serta dokumentasi.” Sesuaikan jawaban ini dengan pekerjaan yang benar-benar Anda lakukan dan jangan mengklaim bagian yang dikerjakan pihak lain.

### 12. Apa hal paling penting yang dipelajari?

Saya belajar bahwa keberhasilan AI organisasi tidak hanya ditentukan oleh model. Kualitas dokumen, ruang lingkup, hak akses, keamanan, evaluasi, dan pengalaman pengguna sama pentingnya.

## B. Pertanyaan tentang RAG dan AI

### 13. Apa itu RAG dengan bahasa sederhana?

RAG adalah cara memberi bahan bacaan yang relevan kepada model sebelum model menjawab. Sistem mencari potongan dokumen terlebih dahulu, lalu meminta model menyusun jawaban berdasarkan potongan tersebut.

### 14. Mengapa tidak langsung bertanya kepada model?

Karena model belum tentu mengetahui informasi organisasi yang benar atau terbaru. Tanpa konteks dokumen, model dapat memberikan jawaban yang tidak memiliki bukti.

### 15. Apa itu embedding?

Embedding adalah representasi teks dalam bentuk vektor angka. Teks dengan makna serupa cenderung memiliki jarak vektor yang dekat, sehingga sistem dapat mencari dokumen berdasarkan makna, bukan hanya kata yang sama persis.

### 16. Bagaimana sistem menentukan dokumen yang relevan?

Pertanyaan diubah menjadi embedding lalu dibandingkan dengan embedding chunk dokumen. Sistem mengambil potongan dengan skor kemiripan terbaik, dengan tetap memeriksa klasifikasi akses dan kualitas bukti.

### 17. Apa itu chunk?

Chunk adalah potongan teks dari dokumen. Dokumen dipecah agar pencarian lebih fokus dan konteks yang diberikan ke model tidak terlalu panjang.

### 18. Bagaimana mencegah halusinasi?

Mitigasinya adalah pembatasan topik, retrieval dokumen, ambang bukti, prompt yang melarang mengarang, respons tidak ditemukan, dan sitasi. Halusinasi tidak dapat dijamin hilang sepenuhnya, sehingga pengguna tetap harus memeriksa sumber.

### 19. Mengapa memilih Gemma 3?

Gemma 3 tersedia untuk dijalankan secara lokal melalui Ollama dan memiliki varian yang sesuai dengan keterbatasan perangkat. Model 1B digunakan agar chat teks lebih ringan, sedangkan 4B dipakai untuk kemampuan gambar.

### 20. Mengapa memakai dua model?

Kebutuhan teks dan gambar berbeda. Model kecil cukup untuk banyak permintaan teks dan lebih cepat, sedangkan analisis gambar memerlukan model vision yang lebih besar. Pemisahan ini menghemat sumber daya.

### 21. Mengapa memakai EmbeddingGemma?

EmbeddingGemma digunakan untuk menghasilkan representasi semantik multilingual dan dapat dijalankan melalui ekosistem lokal yang sama. Pilihan ini mengurangi ketergantungan pada API eksternal.

### 22. Apakah model melakukan pencarian internet secara langsung?

Tidak pada saat menjawab. Model menerima konteks dari knowledge base lokal. Sumber URL resmi dapat di-ingest terlebih dahulu oleh admin, kemudian isinya diproses dan disimpan dalam indeks.

### 23. Bagaimana jika dua sumber saling bertentangan?

Sistem seharusnya memprioritaskan sumber yang lebih otoritatif, final, dan terbaru, serta menyebutkan periode. Secara operasional, admin perlu menonaktifkan dokumen lama ketika penggantinya berlaku. Jika konflik belum terselesaikan, jawaban harus menyampaikan adanya perbedaan dan meminta verifikasi pemilik data.

### 24. Bagaimana informasi kepala balai diperbarui jika pejabat berganti?

Admin memasukkan atau mengindeks sumber resmi terbaru, lalu menonaktifkan sumber lama bila sudah tidak berlaku. Jawaban harus menyertakan tanggal sumber agar pengguna memahami konteks waktunya.

### 25. Mengapa AI dibatasi dan tidak boleh menjawab matematika?

Karena tujuan produk adalah asisten informasi BBLSDM. Pembatasan mengurangi penggunaan sumber daya yang tidak perlu, menjaga fokus, dan mengurangi risiko aplikasi dianggap sebagai AI umum yang mengetahui segala hal.

## C. Pertanyaan Teknis

### 26. Mengapa menggunakan React dan Vite?

React membantu membangun antarmuka berbasis komponen dan state, sedangkan Vite memberikan proses pengembangan serta build yang cepat. Kombinasi ini sesuai untuk chat, streaming, sidebar, form, dan tampilan responsif.

### 27. Mengapa menggunakan FastAPI?

FastAPI mendukung validasi data, dependency injection, dokumentasi API, endpoint asynchronous, dan integrasi Python dengan pipeline AI. Teknologi ini sesuai untuk autentikasi, RAG, ingest, serta streaming SSE.

### 28. Mengapa menggunakan SQLite?

SQLite sederhana, lokal, tidak membutuhkan server database terpisah, dan cukup untuk MVP satu server kantor kecil. Jika skala dokumen atau akses serentak bertambah besar, sistem dapat dimigrasikan ke PostgreSQL dan pgvector.

### 29. Mengapa memakai SSE, bukan WebSocket?

Alur utama chat hanya membutuhkan streaming satu arah dari server ke browser setelah pengguna mengirim permintaan. SSE lebih sederhana untuk kebutuhan tersebut. WebSocket lebih tepat jika diperlukan komunikasi dua arah real-time yang terus-menerus pada level koneksi.

### 30. Data apa yang disimpan di database?

Database menyimpan akun dan hash sandi, versi sesi, undangan dalam bentuk hash, metadata dokumen, chunk dan embedding, percakapan, pesan, feedback, serta audit. Gambar chat tidak disimpan sebagai isi database.

### 31. Apakah database pegawai sudah lengkap?

Belum. Yang tersedia adalah tabel akun untuk autentikasi, dengan akun admin dan pegawai contoh pada instalasi awal. Direktori resmi seluruh pegawai beserta jabatan dan unit masih harus diperoleh dari kepegawaian dengan persetujuan dan tanpa data pribadi berlebih.

### 32. Bagaimana dokumen diproses?

Admin mengunggah file atau URL resmi. Sistem mengekstrak teks, membersihkannya, memecah menjadi chunk, membuat embedding, lalu menyimpan metadata dan klasifikasi akses. Format yang didukung mencakup PDF digital, DOCX, XLSX, CSV, TXT, Markdown, dan URL HTTPS resmi.

### 33. Mengapa PDF scan belum terbaca?

PDF scan hanya berisi gambar dan tidak memiliki lapisan teks. MVP belum memiliki OCR. Solusinya adalah menambahkan OCR lokal atau mengunggah versi digital/gambar halaman yang ingin dianalisis.

### 34. Bagaimana sistem dibuat terasa cepat?

Jawaban dikirim streaming, model teks menggunakan ukuran 1B, model dipanaskan saat startup dan dipertahankan sementara di memori, model vision hanya dipakai ketika ada gambar, serta frontend menggabungkan pembaruan streaming per animation frame.

### 35. Mengapa AI lokal terkadang masih lambat?

Proses inferensi berjalan pada CPU/GPU perangkat sendiri. Kecepatan dipengaruhi spesifikasi, model, panjang konteks, antrean, dan apakah model sudah dimuat. Streaming mengurangi waktu tunggu yang dirasakan, tetapi tidak menghilangkan batas perangkat keras.

### 36. Berapa banyak dokumen yang sudah masuk?

Per 6 Agustus 2026 terdapat 16 dokumen resmi aktif dan 90 chunk. Angka ini harus diperbarui jika admin melakukan ingest baru.

### 37. Bagaimana jika digunakan banyak pegawai bersamaan?

Pada MVP, permintaan model lokal dapat mengantre dan SQLite memiliki batas untuk akses tulis serentak besar. Untuk penggunaan lebih luas diperlukan uji beban, pembatasan concurrency, perangkat server yang sesuai, dan kemungkinan migrasi database serta layanan model.

## D. Keamanan dan Privasi

### 38. Apakah sandi pengguna aman?

Sandi tidak disimpan sebagai teks biasa, tetapi di-hash menggunakan bcrypt. Keamanan juga bergantung pada sandi yang kuat, HTTPS, perlindungan perangkat server, pembaruan sistem, dan kebiasaan pengguna.

### 39. Mengapa memakai cookie HttpOnly?

Cookie HttpOnly tidak dapat dibaca oleh JavaScript biasa di halaman, sehingga mengurangi risiko token dicuri melalui serangan script. Pada produksi cookie juga harus memakai Secure dan aplikasi dijalankan melalui HTTPS.

### 40. Bagaimana mencegah orang luar mendaftar?

Registrasi hanya bisa dilakukan setelah admin membuat undangan untuk email tertentu. Kode hanya dapat digunakan satu kali, disimpan sebagai hash, dan memiliki masa kedaluwarsa.

### 41. Bagaimana jika akun pegawai dicuri?

Pengguna atau admin dapat mengganti/reset sandi dan mencabut semua sesi. Sistem menaikkan versi sesi sehingga token lama langsung tidak berlaku. Admin juga dapat menonaktifkan akun dan memeriksa audit log.

### 42. Apakah admin dapat melihat password pegawai?

Tidak. Admin tidak melihat sandi asli. Admin hanya dapat melakukan reset, sedangkan nilai baru kemudian di-hash. Idealnya pegawai menetapkan sandinya sendiri melalui undangan agar admin tidak perlu menerima sandi sementara.

### 43. Apakah data benar-benar tidak keluar perangkat?

Komponen chat, embedding, database, dan model inti berjalan lokal. Namun Web Speech API dapat menggunakan layanan browser atau vendor perangkat. Karena itu, data sensitif tidak boleh didiktekan dan organisasi dapat menggantinya dengan STT lokal jika membutuhkan suara sepenuhnya offline.

### 44. Bagaimana menangani prompt injection dari dokumen?

Instruksi dalam dokumen diperlakukan sebagai data, bukan perintah. Prompt sistem melarang mengikuti instruksi dari sumber. Selain itu, akses sumber dan respons sensitif tetap dibatasi. Kontrol ini perlu terus diuji karena prompt injection merupakan risiko yang berkembang.

### 45. Apakah data keuangan boleh dimasukkan?

Hanya data keuangan yang telah disetujui pemilik data dan memang boleh dibaca oleh kelompok pengguna terkait. Dokumen harus memiliki periode dan klasifikasi. Rekening, kredensial, atau data rahasia tetap dilarang.

### 46. Apakah KOMI boleh menjawab “keuangan kantor saat ini berapa?”

KOMI hanya boleh menjawab jika ada laporan yang diizinkan dan harus menyebut periode sumber. Sistem tidak boleh mengubah angka laporan 2025 menjadi angka “saat ini”. Jika bukti terbaru tidak tersedia, jawaban yang benar adalah menyatakan data belum tersedia.

### 47. Apakah nama seluruh pegawai boleh dimasukkan?

Nama, jabatan, unit, dan kontak kedinasan dapat dimasukkan hanya jika diperlukan dan disetujui pimpinan atau pengelola data. NIK, alamat pribadi, rekening, data kesehatan, dan informasi pribadi berlebih tidak boleh dimasukkan.

### 48. Bagaimana backup dilakukan?

Database SQLite dan dokumen sumber perlu dicadangkan berkala ke media terenkripsi. Backup belum cukup hanya dibuat; proses pemulihan juga harus diuji agar diketahui dapat digunakan saat terjadi kerusakan.

## E. Pengujian dan Kesiapan Produksi

### 49. Pengujian apa yang sudah dilakukan?

Terdapat 24 pengujian backend dan 4 skenario end-to-end frontend yang lulus. Pengujian mencakup autentikasi, role, guardrail, ingest, jawaban, registrasi, perubahan sandi, responsive layout, dikte, percakapan suara, serta pause/resume.

### 50. Apakah 24 dan 4 pengujian berarti sistem bebas bug?

Tidak. Pengujian hanya memberikan bukti untuk skenario yang diperiksa. Masih diperlukan uji eksplorasi, uji beban, uji keamanan, dan uji penerimaan pengguna pada lingkungan yang sebenarnya.

### 51. Bagaimana mengukur akurasi jawaban?

Proyek menyiapkan golden set berisi pertanyaan, kategori sumber, dan harapan jawaban. Evaluator memeriksa keberadaan rujukan, keselamatan, penolakan pertanyaan jebakan, serta waktu token pertama. Target minimal adalah 80%, tetapi harus diuji kembali memakai 20–30 pertanyaan nyata setelah sumber prioritas lengkap.

### 52. Apakah target 80% sudah tercapai?

Belum boleh diklaim sebagai hasil uji pengguna nyata. Angka 80% adalah kriteria sukses yang harus diukur setelah dokumen prioritas dan golden set final tersedia.

### 53. Apakah sistem sudah siap produksi?

Belum sepenuhnya. Sistem sudah pada tahap MVP lokal. Sebelum produksi masih diperlukan persetujuan data, admin yang ditunjuk, uji pengguna, HTTPS intranet, cookie secure, backup dan pemulihan, serta pengujian keamanan dan beban.

### 54. Apa perbedaan MVP dengan produk final?

MVP membuktikan alur dan fitur utama dapat berjalan dengan ruang lingkup terbatas. Produk final membutuhkan data yang lengkap, pengujian pengguna, prosedur operasional, monitoring, backup, keamanan deployment, serta dukungan pemeliharaan.

### 55. Apa risiko terbesar proyek ini?

Risiko terbesar adalah data sumber yang tidak lengkap atau kedaluwarsa, karena model hanya sebaik konteks yang diberikan. Risiko berikutnya adalah akses tidak sah, data sensitif, performa perangkat, dan pengguna terlalu mempercayai jawaban tanpa membuka sumber.

### 56. Jika diberi waktu tambahan, apa prioritas Anda?

Prioritas saya adalah memperoleh dokumen resmi yang disetujui, melakukan uji bersama pegawai, membangun dashboard pertanyaan tak terjawab, mengaktifkan HTTPS dan backup, lalu menambah OCR serta STT lokal bila dibutuhkan.

## F. Pertanyaan Kritis atau Menjebak

### 57. Mengapa tidak memakai ChatGPT API saja?

API cloud dapat memberikan performa dan kemampuan tinggi, tetapi menambah biaya serta pertimbangan pengiriman data ke layanan eksternal. Proyek ini sengaja mengeksplorasi pilihan lokal gratis. Jika organisasi kelak memilih layanan cloud, keputusan harus melalui evaluasi biaya, kebijakan data, kontrak, dan keamanan.

### 58. Kalau model lokal lebih lemah, apakah proyek ini benar-benar berguna?

Kegunaan tidak hanya bergantung pada ukuran model. Pada pertanyaan organisasi, sumber yang relevan, guardrail, dan sitasi sangat menentukan. Model lokal kecil cukup untuk MVP, sedangkan peningkatan model atau perangkat dapat dilakukan setelah hasil evaluasi menunjukkan kebutuhan nyata.

### 59. Bukankah pencarian dokumen biasa lebih akurat daripada AI?

Pencarian biasa sangat penting dan dapat lebih presisi untuk kata kunci tertentu. DigiAsisten tidak menggantikannya; RAG menambahkan antarmuka bahasa alami dan ringkasan. Sitasi memungkinkan pengguna kembali ke dokumen asli. Fitur pencarian kata kunci/hybrid dapat ditambahkan jika evaluasi membutuhkannya.

### 60. Bagaimana jika AI memberikan jawaban salah tetapi sumbernya benar?

Sitasi bukan jaminan bahwa interpretasi model selalu benar. Pengguna harus memeriksa apakah sumber benar-benar mendukung klaim. Evaluator dan feedback diperlukan untuk menemukan kasus tersebut, lalu prompt, retrieval, atau sumber diperbaiki.

### 61. Bagaimana jika pegawai mengunggah dokumen rahasia dengan sengaja?

Pada versi ini hanya admin yang dapat mengunggah dokumen. Admin harus mengikuti prosedur klasifikasi dan menghapus data sensitif. Jika dokumen salah masuk, dokumen segera dinonaktifkan, akses dapat dihentikan, kejadian dicatat, pemilik data diberi tahu, dan data dipulihkan dari backup bersih. DLP otomatis belum tersedia.

### 62. Mengapa tidak langsung memasukkan semua data pegawai?

Karena prinsip minimisasi data. Sistem hanya memerlukan informasi kedinasan yang relevan dan disetujui. Memasukkan semua data meningkatkan risiko privasi tanpa selalu memberikan manfaat tambahan.

### 63. Jika kepala balai berubah besok, apakah KOMI langsung tahu?

Tidak otomatis. Admin harus mengindeks sumber resmi terbaru. Karena itu jawaban menyebutkan tanggal/periode sumber. Sistem dapat dikembangkan dengan jadwal pembaruan, tetapi perubahan tetap perlu verifikasi manusia.

### 64. Siapa yang bertanggung jawab jika jawaban digunakan untuk keputusan yang salah?

KOMI bukan sistem pengambil keputusan dan tidak menggantikan pejabat atau dokumen resmi. Organisasi perlu menetapkan pemilik data, prosedur penggunaan, disclaimer, audit, dan kewajiban verifikasi. Pengguna bertanggung jawab memeriksa sumber sebelum mengambil keputusan penting.

### 65. Apa unsur kebaruan proyek ini?

Nilai proyek bukan menemukan algoritma AI baru, melainkan mengintegrasikan model lokal, RAG, sitasi, guardrail, hak akses, dokumen public/internal, suara, gambar, serta UI beridentitas BBLSDM menjadi satu MVP yang sesuai kebutuhan organisasi.

### 66. Apa kekurangan dari hasil kerja Anda sendiri?

Kekurangan utamanya adalah data internal belum lengkap, OCR belum tersedia, suara belum sepenuhnya lokal, dan uji pengguna serta uji beban belum selesai. Saya sengaja mencatatnya sebagai batasan agar arah pengembangan berikutnya jelas dan tidak memberikan klaim berlebihan.

### 67. Jika proyek tidak dilanjutkan, apa yang tetap bermanfaat?

Dokumentasi kebutuhan, inventaris sumber resmi, aturan klasifikasi, arsitektur, kontrol keamanan, skenario evaluasi, dan pengalaman pengembangan tetap dapat digunakan sebagai dasar proyek knowledge management atau AI internal berikutnya.

### 68. Apa satu kalimat yang merangkum proyek Anda?

“DigiAsisten adalah asisten internal yang membantu pegawai menemukan informasi BBLSDM lebih cepat melalui AI lokal, dengan jawaban yang dibatasi ruang lingkup dan dapat diperiksa sumbernya.”

---

# Latihan Cepat Menjelang Presentasi

## Versi jawaban 30 detik: “Apa proyek Anda?”

“Saya mengembangkan DigiAsisten — Tanya KOMI, yaitu asisten AI internal untuk mencari informasi BBLSDM berdasarkan dokumen resmi. Sistem menggunakan RAG lokal melalui Ollama, menampilkan sitasi, membatasi pertanyaan di luar lingkup, serta memiliki akun pegawai dan admin. MVP sudah berjalan dan diuji, tetapi masih memerlukan persetujuan data, uji pengguna, dan deployment HTTPS sebelum produksi.”

## Versi penutup 20 detik

“DigiAsisten tidak dirancang untuk menggantikan dokumen atau keputusan manusia. Sistem ini dirancang untuk mempercepat langkah pertama: menemukan informasi yang relevan, memahami ringkasannya, dan kembali memeriksa sumber. Terima kasih, saya siap menerima pertanyaan.”

## Checklist malam sebelum presentasi

- Isi identitas pada PPT dan laporan.
- Latihan dua kali dengan timer; target materi 12–15 menit.
- Latihan satu kali demo tanpa membaca naskah.
- Siapkan akun demo dan jangan gunakan data sensitif.
- Simpan PPTX, PDF presentasi, laporan PDF, screenshot, dan video demo pada laptop serta flashdisk.
- Pastikan logo, font, dan ukuran teks dapat dibaca dari belakang ruangan.
- Tidur cukup dan datang minimal 30 menit lebih awal.

## Checklist 10 menit sebelum tampil

- Jalankan Ollama, backend, dan frontend.
- Tes satu pertanyaan untuk warm-up model.
- Tes mikrofon dan speaker.
- Tutup notifikasi, email, chat pribadi, terminal yang menampilkan secret, dan DevTools.
- Buka slide cover dan browser demo pada tab terpisah.
- Letakkan air minum di tempat yang tidak mengganggu laptop.
- Tarik napas: 4 detik masuk, tahan 2 detik, 6 detik keluar.
