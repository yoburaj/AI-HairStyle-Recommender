"""BookingService ORM model (historical price & duration snapshot)."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Computed, DateTime, ForeignKey, Index, Integer, Numeric, SmallInteger, String, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.booking import Booking
    from app.models.service import Service


class BookingService(Base):
    __tablename__ = "booking_services"
    __table_args__ = (
        CheckConstraint("service_price >= 0", name="chk_booking_service_price"),
        CheckConstraint("duration_minutes > 0", name="chk_booking_service_duration"),
        CheckConstraint("quantity > 0", name="chk_booking_service_quantity"),
        UniqueConstraint("booking_id", "service_id", name="uq_booking_service_item"),
        Index("idx_booking_services_booking", "booking_id"),
        Index("idx_booking_services_service", "service_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    booking_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False
    )
    service_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("services.id", ondelete="RESTRICT"), nullable=False
    )
    service_name_snapshot: Mapped[str] = mapped_column(String(120), nullable=False)
    service_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text("1"))
    line_total: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), Computed("service_price * quantity", persisted=True)
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    booking: Mapped[Booking] = relationship(back_populates="booking_services")
    service: Mapped[Service] = relationship(back_populates="booking_items")
