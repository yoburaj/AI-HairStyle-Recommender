"""Booking ORM model with PostgreSQL GiST exclusion constraint against overlapping appointments."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CHAR, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func, text
from sqlalchemy.dialects.postgresql import ExcludeConstraint, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.enums import BookingStatus, PaymentModeType, booking_status_enum, payment_mode_enum

if TYPE_CHECKING:
    from app.models.barber import Barber
    from app.models.booking_service import BookingService
    from app.models.face_analysis import FaceAnalysis
    from app.models.hairstyle import Hairstyle
    from app.models.payment import Payment
    from app.models.refund import Refund
    from app.models.review import Review
    from app.models.user import User


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    booking_reference: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    barber_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("barbers.id", ondelete="RESTRICT"), nullable=False
    )
    hairstyle_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hairstyles.id", ondelete="SET NULL")
    )
    face_analysis_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("face_analysis.id", ondelete="SET NULL")
    )
    rescheduled_from_booking_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="SET NULL")
    )
    booking_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    booking_start: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    booking_end: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, server_default=text("0.00")
    )
    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, server_default=text("0.00")
    )
    total_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), nullable=False, server_default=text("'INR'"))
    payment_mode: Mapped[PaymentModeType] = mapped_column(
        payment_mode_enum, nullable=False, server_default=text("'online'")
    )
    status: Mapped[BookingStatus] = mapped_column(
        booking_status_enum, nullable=False, server_default=text("'pending'")
    )
    customer_notes: Mapped[str | None] = mapped_column(Text)
    cancellation_reason: Mapped[str | None] = mapped_column(Text)
    cancelled_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("total_duration_minutes > 0", name="chk_booking_duration_positive"),
        CheckConstraint("subtotal_amount >= 0", name="chk_booking_subtotal_nonnegative"),
        CheckConstraint("discount_amount >= 0", name="chk_booking_discount_nonnegative"),
        CheckConstraint("tax_amount >= 0", name="chk_booking_tax_nonnegative"),
        CheckConstraint("total_amount >= 0", name="chk_booking_total_nonnegative"),
        CheckConstraint("booking_end > booking_start", name="chk_booking_time_order"),
        CheckConstraint(
            "total_amount = subtotal_amount - discount_amount + tax_amount",
            name="chk_booking_total_math",
        ),
        ExcludeConstraint(
            ("barber_id", "="),
            (func.tstzrange(booking_start, booking_end, "[)"), "&&"),
            name="excl_no_overlapping_barber_bookings",
            where=text("status IN ('confirmed', 'in_progress')"),
            using="gist",
        ),
        Index("idx_bookings_user_created", "user_id", text("created_at DESC")),
        Index("idx_bookings_barber_date_status", "barber_id", "booking_date", "status"),
        Index("idx_bookings_status_start", "status", "booking_start"),
    )

    user: Mapped[User] = relationship(back_populates="bookings")
    barber: Mapped[Barber] = relationship(back_populates="bookings")
    hairstyle: Mapped[Hairstyle | None] = relationship(back_populates="bookings")
    face_analysis: Mapped[FaceAnalysis | None] = relationship(back_populates="bookings")
    rescheduled_from: Mapped[Booking | None] = relationship(remote_side=[id])
    booking_services: Mapped[list[BookingService]] = relationship(
        back_populates="booking", cascade="all, delete-orphan"
    )
    payments: Mapped[list[Payment]] = relationship(back_populates="booking")
    refunds: Mapped[list[Refund]] = relationship(back_populates="booking")
    review: Mapped[Review | None] = relationship(
        back_populates="booking", uselist=False, cascade="all, delete-orphan"
    )
