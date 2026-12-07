"""Database initialization and utility startup helpers."""

from __future__ import annotations

from sqlalchemy import text

from app.database.database import engine


def check_database_connection() -> bool:
    """Verify PostgreSQL connectivity at startup or via CLI check."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True
