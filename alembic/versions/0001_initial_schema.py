"""Initial PostgreSQL schema for AI-Powered Hairstyle Recommendation & Booking Application.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-07
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "sql" / "01_schema.sql"


def upgrade() -> None:
    schema_sql = SQL_SCHEMA_PATH.read_text(encoding="utf-8")
    op.execute(schema_sql)


def downgrade() -> None:
    op.execute(
        """
        DROP TABLE IF EXISTS virtual_previews CASCADE;
        DROP TABLE IF EXISTS reviews CASCADE;
        DROP TABLE IF EXISTS refunds CASCADE;
        DROP TABLE IF EXISTS payments CASCADE;
        DROP TABLE IF EXISTS booking_services CASCADE;
        DROP TABLE IF EXISTS bookings CASCADE;
        DROP TABLE IF EXISTS barber_availability CASCADE;
        DROP TABLE IF EXISTS barbers CASCADE;
        DROP TABLE IF EXISTS services CASCADE;
        DROP TABLE IF EXISTS favorite_hairstyles CASCADE;
        DROP TABLE IF EXISTS ai_recommendations CASCADE;
        DROP TABLE IF EXISTS hairstyles CASCADE;
        DROP TABLE IF EXISTS face_analysis CASCADE;
        DROP TABLE IF EXISTS users CASCADE;

        DROP FUNCTION IF EXISTS fn_refresh_barber_rating_stats() CASCADE;
        DROP FUNCTION IF EXISTS fn_validate_review_booking() CASCADE;
        DROP FUNCTION IF EXISTS fn_set_updated_at() CASCADE;

        DROP TYPE IF EXISTS refund_status CASCADE;
        DROP TYPE IF EXISTS payment_status CASCADE;
        DROP TYPE IF EXISTS payment_method_type CASCADE;
        DROP TYPE IF EXISTS payment_mode_type CASCADE;
        DROP TYPE IF EXISTS booking_status CASCADE;
        DROP TYPE IF EXISTS hair_length_type CASCADE;
        DROP TYPE IF EXISTS hairstyle_category CASCADE;
        DROP TYPE IF EXISTS face_shape_type CASCADE;
        DROP TYPE IF EXISTS user_role CASCADE;
        """
    )
