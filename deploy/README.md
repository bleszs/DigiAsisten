# HTTPS intranet DigiAsisten

Template ini menempatkan Caddy di depan frontend statis dan backend FastAPI. Backend tetap hanya mendengarkan localhost; komputer pegawai mengakses satu alamat HTTPS.

## Persiapan

1. Tim TI menetapkan DNS internal, misalnya `digiasisten.bblsdm.internal`, menuju IP server.
2. Salin `Caddyfile.example` menjadi `Caddyfile`, lalu sesuaikan hostname dan path `frontend/dist`.
3. Ubah `backend/.env`:

```dotenv
ENVIRONMENT=production
COOKIE_SECURE=true
ALLOWED_ORIGINS=https://digiasisten.bblsdm.internal
ALLOWED_HOSTS=digiasisten.bblsdm.internal,127.0.0.1
```

4. Bangun frontend dan jalankan backend hanya di loopback:

```powershell
cd D:\BBLSDM\frontend
npm run build

cd D:\BBLSDM\backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

5. Jalankan Caddy dengan `caddy run --config D:\BBLSDM\deploy\Caddyfile`.

`tls internal` memakai CA internal Caddy. Sertifikat root CA tersebut harus dipasang oleh tim TI ke trust store semua perangkat pegawai. Untuk domain resmi yang dapat menerima sertifikat publik, hapus `tls internal` agar Caddy memakai HTTPS otomatis.

Jangan membuka port 8000 ke jaringan kantor. Buka hanya port 443 pada firewall server dan batasi sumbernya ke jaringan/VPN pegawai.
