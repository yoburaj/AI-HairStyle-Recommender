"""VirtualPreview ORM model."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.face_analysis import FaceAnalysis
    from app.models.hairstyle import Hairstyle
    from app.models.user import User


class VirtualPreview(Base):
    __tablename__ = "virtual_previews"
    __table_args__ = (
        Index(
            "idx_virtual_previews_user_saved",
            "user_id",
            "is_saved",
            text("created_at DESC"),
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    face_analysis_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("face_analysis.id", ondelete="CASCADE"), nullable=False
    )
    hairstyle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hairstyles.id", ondelete="CASCADE"), nullable=False
    )
    original_image_s3_key: Mapped[str] = mapped_column(Text, nullable=False)
    original_image_url: Mapped[str] = mapped_column(Text, nullable=False)
    preview_image_s3_key: Mapped[str] = mapped_column(Text, nullable=False)
    preview_image_url: Mapped[str] = mapped_column(Text, nullable=False)
    preview_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    is_saved: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    deleted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="virtual_previews")
    face_analysis: Mapped[FaceAnalysis] = relationship(back_populates="virtual_previews")
    hairstyle: Mapped[Hairstyle] = relationship(back_populates="virtual_previews")
