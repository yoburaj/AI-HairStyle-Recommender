"""BarberAvailability ORM model."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, SmallInteger, String, Time, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.barber import Barber


class BarberAvailability(Base):
    __tablename__ = "barber_availability"
    __table_args__ = (
        CheckConstraint("day_of_week BETWEEN 0 AND 6", name="chk_avail_dow_range"),
        CheckConstraint(
            "(day_of_week IS NOT NULL AND specific_date IS NULL) "
            "OR (day_of_week IS NULL AND specific_date IS NOT NULL)",
            name="chk_avail_schedule_target",
        ),
        CheckConstraint(
            "(is_available = FALSE AND ((start_time IS NULL AND end_time IS NULL) OR end_time > start_time)) "
            "OR (is_available = TRUE AND start_time IS NOT NULL AND end_time IS NOT NULL AND end_time > start_time)",
            name="chk_avail_time_window",
        ),
        Index(
            "uq_barber_avail_weekly",
            "barber_id",
            "day_of_week",
            "start_time",
            unique=True,
            postgresql_where=text("day_of_week IS NOT NULL"),
        ),
        Index(
            "uq_barber_avail_specific",
            "barber_id",
            "specific_date",
            text("COALESCE(start_time, '00:00:00'::time)"),
            unique=True,
            postgresql_where=text("specific_date IS NOT NULL"),
        ),
        Index("idx_barber_avail_lookup", "barber_id", "day_of_week", "specific_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    barber_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("barbers.id", ondelete="CASCADE"), nullable=False
    )
    day_of_week: Mapped[int | None] = mapped_column(SmallInteger)
    specific_date: Mapped[datetime.date | None] = mapped_column(Date)
    start_time: Mapped[datetime.time | None] = mapped_column(Time)
    end_time: Mapped[datetime.time | None] = mapped_column(Time)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    notes: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    barber: Mapped[Barber] = relationship(back_populates="availabilities")
