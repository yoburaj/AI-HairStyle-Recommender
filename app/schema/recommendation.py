"""Pydantic schemas for AI Recommendations & Favourites."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.schema.hairstyle import HairstyleResponse


class AIRecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    face_analysis_id: uuid.UUID
    hairstyle_id: uuid.UUID
    match_score: Decimal
    rank_order: int
    explanation: str
    matching_factors: dict[str, Any]
    is_selected: bool
    created_at: datetime.datetime
    hairstyle: HairstyleResponse


class FavoriteCreateRequest(BaseModel):
    face_analysis_id: uuid.UUID | None = None
    notes: str | None = Field(default=None, max_length=500)


class FavoriteHairstyleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    hairstyle_id: uuid.UUID
    face_analysis_id: uuid.UUID | None
    notes: str | None
    created_at: datetime.datetime
    hairstyle: HairstyleResponse
