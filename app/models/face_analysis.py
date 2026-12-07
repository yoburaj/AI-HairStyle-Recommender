"""FaceAnalysis ORM model."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Numeric, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.enums import FaceShapeType, face_shape_enum

if TYPE_CHECKING:
    from app.models.ai_recommendation import AIRecommendation
    from app.models.booking import Booking
    from app.models.favorite_hairstyle import FavoriteHairstyle
    from app.models.user import User
    from app.models.virtual_preview import VirtualPreview


class FaceAnalysis(Base):
    __tablename__ = "face_analysis"
    __table_args__ = (
        CheckConstraint("confidence_score >= 0 AND confidence_score <= 1", name="chk_face_confidence"),
        CheckConstraint("consent_given = TRUE", name="chk_face_consent_given"),
        Index(
            "idx_face_analysis_user_created",
            "user_id",
            text("created_at DESC"),
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index("idx_face_analysis_shape", "detected_face_shape"),
        Index("idx_face_analysis_proportions_gin", "facial_proportions", postgresql_using="gin"),
        Index("idx_face_analysis_hair_gin", "hair_characteristics", postgresql_using="gin"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    image_s3_key: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    detected_face_shape: Mapped[FaceShapeType] = mapped_column(face_shape_enum, nullable=False)
    confidence_score: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    facial_proportions: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    hair_characteristics: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    analysis_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    consent_given: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    consent_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    deleted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="face_analyses")
    recommendations: Mapped[list[AIRecommendation]] = relationship(
        back_populates="face_analysis", cascade="all, delete-orphan"
    )
    favorite_hairstyles: Mapped[list[FavoriteHairstyle]] = relationship(back_populates="face_analysis")
    bookings: Mapped[list[Booking]] = relationship(back_populates="face_analysis")
    virtual_previews: Mapped[list[VirtualPreview]] = relationship(
        back_populates="face_analysis", cascade="all, delete-orphan"
    )
