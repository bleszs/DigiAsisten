"""Konfigurasi DigiAsisten.

Mode bawaan sepenuhnya lokal: Ollama untuk chat/vision/embedding dan SQLite
untuk penyimpanan. Tidak ada API key atau layanan AI berbayar yang diperlukan.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "DigiAsisten"
    environment: str = "development"

    # AI lokal melalui Ollama
    ollama_base_url: str = "http://127.0.0.1:11434"
    # Model 1B untuk chat cepat; model 4B hanya dimuat saat gambar dilampirkan.
    model_id: str = "gemma3:1b"
    vision_model_id: str = "gemma3:4b"
    embedding_model: str = "embeddinggemma"
    max_answer_tokens: int = 640
    ollama_context_tokens: int = 8192
    ollama_keep_alive: str = "30m"
    warm_vision_on_startup: bool = True
    max_concurrent_generations: int = 1

    # Database lokal. Path relatif dihitung dari direktori backend saat server dijalankan.
    database_url: str = "sqlite:///./data/digiasisten.db"

    # Sesi dan akun awal. Jalankan `python -m app.setup_local` untuk membuat .env aman.
    jwt_secret: str = ""
    jwt_expire_minutes: int = 8 * 60
    session_cookie_name: str = "digiasisten_session"
    cookie_secure: bool = False
    admin_email: str = "admin@bblsdm.local"
    admin_display_name: str = "Admin DigiAsisten"
    admin_password: str = ""
    employee_email: str = "pegawai@bblsdm.local"
    employee_display_name: str = "Pegawai BBLSDM"
    employee_password: str = ""

    # Keamanan jaringan dan unggahan
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    allowed_hosts: str = "localhost,127.0.0.1"
    allowed_source_hosts: str = (
        "bpsdm.komdigi.go.id,digitalent.komdigi.go.id,jdih.komdigi.go.id"
    )
    max_document_bytes: int = 50 * 1024 * 1024
    max_image_bytes: int = 5 * 1024 * 1024
    login_attempts_per_minute: int = 5
    login_rate_limit_keys: int = 5000
    invitation_expire_hours: int = 48

    # RAG
    top_k: int = 6
    similarity_threshold: float = 0.35
    chunk_tokens: int = 800
    chunk_overlap_tokens: int = 120
    max_question_chars: int = 1200

    @property
    def active_model_id(self) -> str:
        return self.model_id

    @property
    def origin_list(self) -> list[str]:
        return [value.strip() for value in self.allowed_origins.split(",") if value.strip()]

    @property
    def host_list(self) -> list[str]:
        return [value.strip() for value in self.allowed_hosts.split(",") if value.strip()]

    @property
    def source_host_list(self) -> list[str]:
        return [value.strip().lower() for value in self.allowed_source_hosts.split(",") if value.strip()]

    def validate_runtime_security(self) -> None:
        problems: list[str] = []
        if len(self.jwt_secret) < 32:
            problems.append("JWT_SECRET minimal 32 karakter")
        if len(self.admin_password) < 12:
            problems.append("ADMIN_PASSWORD minimal 12 karakter")
        if len(self.employee_password) < 12:
            problems.append("EMPLOYEE_PASSWORD minimal 12 karakter")
        if self.environment == "production" and not self.cookie_secure:
            problems.append("COOKIE_SECURE harus true pada production")
        if problems:
            raise RuntimeError(
                "Konfigurasi keamanan belum siap: " + "; ".join(problems)
                + ". Jalankan `python -m app.setup_local` dari folder backend."
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()


def project_data_dir() -> Path:
    path = Path(__file__).resolve().parents[1] / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path
