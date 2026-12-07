"""User ORM model."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Index, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.enums import UserRole, user_role_enum

if TYPE_CHECKING:
    from app.models.ai_recommendation import AIRecommendation
    from app.models.booking import Booking
    from app.models.face_analysis import FaceAnalysis
    from app.models.favorite_hairstyle import FavoriteHairstyle
    from app.models.payment import Payment
    from app.models.review import Review
    from app.models.virtual_preview import VirtualPreview


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        Index("idx_users_role_active", "role", "is_active", postgresql_where=text("deleted_at IS NULL")),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String(20), unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[UserRole] = mapped_column(
        user_role_enum, nullable=False, server_default=text("'customer'")
    )
    gender: Mapped[str | None] = mapped_column(String(30))
    avatar_s3_key: Mapped[str | None] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    preferred_hair_type: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    email_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    password_reset_token_hash: Mapped[str | None] = mapped_column(Text)
    password_reset_expires_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    last_login_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    face_analyses: Mapped[list[FaceAnalysis]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    ai_recommendations: Mapped[list[AIRecommendation]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    favorite_hairstyles: Mapped[list[FavoriteHairstyle]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    bookings: Mapped[list[Booking]] = relationship(back_populates="user")
    payments: Mapped[list[Payment]] = relationship(back_populates="user")
    reviews: Mapped[list[Review]] = relationship(back_populates="user", cascade="all, delete-orphan")
    virtual_previews: Mapped[list[VirtualPreview]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
