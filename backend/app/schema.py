"""Migrasi SQLite kecil yang aman untuk instalasi lokal tanpa Alembic."""

from sqlalchemy import Engine, inspect, text


def ensure_legacy_schema(engine: Engine) -> None:
    """Tambahkan kolom baru ke database lama; tabel baru dibuat oleh create_all."""
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("users")}
    if "session_version" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE users ADD COLUMN session_version "
                    "INTEGER NOT NULL DEFAULT 0"
                )
            )
