"""Buat konfigurasi lokal aman untuk pemakaian pertama.

Jalankan dari folder backend: `python -m app.setup_local`.
Kredensial hanya dicetak sekali dan `.env` sudah diabaikan oleh Git.
"""

import secrets
from pathlib import Path


def main() -> None:
    target = Path.cwd() / ".env"
    if target.exists():
        raise SystemExit(".env sudah ada; tidak ada file yang ditimpa.")

    admin_password = secrets.token_urlsafe(15)
    employee_password = secrets.token_urlsafe(15)
    jwt_secret = secrets.token_urlsafe(48)
    content = f"""ENVIRONMENT=development
DATABASE_URL=sqlite:///./data/digiasisten.db
OLLAMA_BASE_URL=http://127.0.0.1:11434
MODEL_ID=gemma3:1b
VISION_MODEL_ID=gemma3:4b
EMBEDDING_MODEL=embeddinggemma
JWT_SECRET={jwt_secret}
ADMIN_EMAIL=admin@bblsdm.local
ADMIN_DISPLAY_NAME=Admin DigiAsisten
ADMIN_PASSWORD={admin_password}
EMPLOYEE_EMAIL=pegawai@bblsdm.local
EMPLOYEE_DISPLAY_NAME=Pegawai BBLSDM
EMPLOYEE_PASSWORD={employee_password}
COOKIE_SECURE=false
"""
    target.write_text(content, encoding="utf-8")
    print("Konfigurasi aman dibuat di backend/.env")
    print(f"Admin   : admin@bblsdm.local / {admin_password}")
    print(f"Pegawai : pegawai@bblsdm.local / {employee_password}")
    print("Simpan kredensial di pengelola kata sandi kantor; output ini tidak disimpan ulang.")


if __name__ == "__main__":
    main()
