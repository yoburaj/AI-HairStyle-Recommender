"""Pydantic schemas for Module 9: Customer Reviews & Barber Ratings."""

from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreateRequest(BaseModel):
    booking_id: uuid.UUID
    rating: int = Field(ge=1, le=5)
    hairstyle_satisfaction_rating: int | None = Field(default=None, ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1500)


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    booking_id: uuid.UUID
    user_id: uuid.UUID
    customer_name: str | None = None
    barber_id: uuid.UUID
    barber_name: str | None = None
    rating: int
    hairstyle_satisfaction_rating: int | None
    comment: str | None
    is_published: bool
    created_at: datetime.datetime
