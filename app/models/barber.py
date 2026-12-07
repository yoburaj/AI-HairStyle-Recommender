"""Barber ORM model (single-shop barbers)."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, Index, Integer, Numeric, SmallInteger, String, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.barber_availability import BarberAvailability
    from app.models.booking import Booking
    from app.models.review import Review


class Barber(Base):
    __tablename__ = "barbers"
    __table_args__ = (
        CheckConstraint("experience_years >= 0", name="chk_barber_experience"),
        CheckConstraint("average_rating >= 0 AND average_rating <= 5", name="chk_barber_avg_rating"),
        CheckConstraint("total_reviews >= 0", name="chk_barber_total_reviews"),
        Index("idx_barbers_active_rating", "is_active", text("average_rating DESC")),
        Index("idx_barbers_specializations_gin", "specializations", postgresql_using="gin"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    bio: Mapped[str | None] = mapped_column(Text)
    experience_years: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    specializations: Mapped[list[str]] = mapped_column(
        ARRAY(Text), nullable=False, server_default=text("'{}'")
    )
    profile_image_s3_key: Mapped[str | None] = mapped_column(Text)
    profile_image_url: Mapped[str | None] = mapped_column(Text)
    average_rating: Mapped[Decimal] = mapped_column(
        Numeric(3, 2), nullable=False, server_default=text("0.00")
    )
    total_reviews: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    deleted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    availabilities: Mapped[list[BarberAvailability]] = relationship(
        back_populates="barber", cascade="all, delete-orphan"
    )
    bookings: Mapped[list[Booking]] = relationship(back_populates="barber")
    reviews: Mapped[list[Review]] = relationship(back_populates="barber", cascade="all, delete-orphan")
