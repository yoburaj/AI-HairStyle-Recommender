"""Pydantic schemas for Module 2: AI Face Analysis."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import FaceShapeType


class FaceAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    image_url: str
    detected_face_shape: FaceShapeType
    confidence_score: Decimal
    facial_proportions: dict[str, Any]
    hair_characteristics: dict[str, Any]
    analysis_metadata: dict[str, Any]
    consent_given: bool
    consent_at: datetime.datetime
    created_at: datetime.datetime
