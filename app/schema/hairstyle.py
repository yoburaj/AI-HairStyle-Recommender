"""Pydantic schemas for Hairstyle Catalogue."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict

from app.models.enums import FaceShapeType, HairLengthType, HairstyleCategory


class HairstyleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str
    image_url: str
    suitable_face_shapes: list[FaceShapeType]
    suitable_hair_types: list[str]
    hair_length: HairLengthType
    category: HairstyleCategory
    maintenance_level: str
    is_trending: bool
    is_active: bool
