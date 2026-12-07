"""FavoriteHairstyle ORM model."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Text, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.face_analysis import FaceAnalysis
    from app.models.hairstyle import Hairstyle
    from app.models.user import User


class FavoriteHairstyle(Base):
    __tablename__ = "favorite_hairstyles"
    __table_args__ = (
        UniqueConstraint("user_id", "hairstyle_id", name="uq_favorite_user_hairstyle"),
        Index("idx_favorite_hairstyles_user", "user_id", text("created_at DESC")),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    hairstyle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hairstyles.id", ondelete="CASCADE"), nullable=False
    )
    face_analysis_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("face_analysis.id", ondelete="SET NULL")
    )
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="favorite_hairstyles")
    hairstyle: Mapped[Hairstyle] = relationship(back_populates="favorited_by")
    face_analysis: Mapped[FaceAnalysis | None] = relationship(back_populates="favorite_hairstyles")
