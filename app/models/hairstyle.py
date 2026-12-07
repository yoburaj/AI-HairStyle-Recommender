"""Hairstyle catalogue ORM model."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, Index, String, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.enums import (
    FaceShapeType,
    HairLengthType,
    HairstyleCategory,
    face_shape_enum,
    hair_length_enum,
    hairstyle_category_enum,
)

if TYPE_CHECKING:
    from app.models.ai_recommendation import AIRecommendation
    from app.models.booking import Booking
    from app.models.favorite_hairstyle import FavoriteHairstyle
    from app.models.virtual_preview import VirtualPreview


class Hairstyle(Base):
    __tablename__ = "hairstyles"
    __table_args__ = (
        CheckConstraint("cardinality(suitable_face_shapes) > 0", name="chk_hairstyle_face_shapes_nonempty"),
        CheckConstraint("cardinality(suitable_hair_types) > 0", name="chk_hairstyle_hair_types_nonempty"),
        CheckConstraint("maintenance_level IN ('low', 'medium', 'high')", name="chk_hairstyle_maintenance"),
        Index("idx_hairstyles_category_active", "category", "is_active"),
        Index("idx_hairstyles_length_active", "hair_length", "is_active"),
        Index("idx_hairstyles_trending", "is_trending", postgresql_where=text("is_active = TRUE")),
        Index("idx_hairstyles_face_shapes_gin", "suitable_face_shapes", postgresql_using="gin"),
        Index("idx_hairstyles_hair_types_gin", "suitable_hair_types", postgresql_using="gin"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image_s3_key: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    suitable_face_shapes: Mapped[list[FaceShapeType]] = mapped_column(
        ARRAY(face_shape_enum), nullable=False
    )
    suitable_hair_types: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    hair_length: Mapped[HairLengthType] = mapped_column(hair_length_enum, nullable=False)
    category: Mapped[HairstyleCategory] = mapped_column(hairstyle_category_enum, nullable=False)
    maintenance_level: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'medium'")
    )
    is_trending: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    deleted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    recommendations: Mapped[list[AIRecommendation]] = relationship(
        back_populates="hairstyle", cascade="all, delete-orphan"
    )
    favorited_by: Mapped[list[FavoriteHairstyle]] = relationship(
        back_populates="hairstyle", cascade="all, delete-orphan"
    )
    bookings: Mapped[list[Booking]] = relationship(back_populates="hairstyle")
    virtual_previews: Mapped[list[VirtualPreview]] = relationship(
        back_populates="hairstyle", cascade="all, delete-orphan"
    )
