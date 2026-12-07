"""AIRecommendation ORM model."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Numeric, SmallInteger, Text, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

if TYPE_CHECKING:
    from app.models.face_analysis import FaceAnalysis
    from app.models.hairstyle import Hairstyle
    from app.models.user import User


class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"
    __table_args__ = (
        CheckConstraint("match_score >= 0 AND match_score <= 100", name="chk_ai_rec_score"),
        CheckConstraint("rank_order > 0", name="chk_ai_rec_rank"),
        UniqueConstraint("face_analysis_id", "hairstyle_id", name="uq_ai_rec_analysis_hairstyle"),
        Index("idx_ai_rec_analysis_rank", "face_analysis_id", "rank_order"),
        Index("idx_ai_rec_user_created", "user_id", text("created_at DESC")),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    face_analysis_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("face_analysis.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    hairstyle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hairstyles.id", ondelete="CASCADE"), nullable=False
    )
    match_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    rank_order: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    matching_factors: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    is_selected: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    face_analysis: Mapped[FaceAnalysis] = relationship(back_populates="recommendations")
    user: Mapped[User] = relationship(back_populates="ai_recommendations")
    hairstyle: Mapped[Hairstyle] = relationship(back_populates="recommendations")
