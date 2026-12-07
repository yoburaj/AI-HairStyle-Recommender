"""Pydantic schemas for customer/admin profile management."""

from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import UserRole


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=8, max_length=20, pattern=r"^\+?[0-9\-\s]{8,20}$")
    gender: str | None = Field(default=None, max_length=30)
    preferred_hair_type: str | None = Field(default=None, max_length=50)


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: EmailStr
    phone: str | None
    role: UserRole
    gender: str | None
    avatar_url: str | None
    preferred_hair_type: str | None
    is_active: bool
    email_verified: bool
    last_login_at: datetime.datetime | None
    created_at: datetime.datetime
