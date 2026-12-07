"""Pydantic schemas for Module 4: Virtual Hairstyle Preview."""

from __future__ import annotations

import datetime
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict


class VirtualPreviewCreateRequest(BaseModel):
    face_analysis_id: uuid.UUID
    hairstyle_id: uuid.UUID
    save_preview: bool = True


class VirtualPreviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    face_analysis_id: uuid.UUID
    hairstyle_id: uuid.UUID
    original_image_url: str
    preview_image_url: str
    preview_metadata: dict[str, Any]
    is_saved: bool
    created_at: datetime.datetime
