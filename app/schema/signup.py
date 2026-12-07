"""Pydantic schemas for registration & password reset flows."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=8, max_length=20, pattern=r"^\+?[0-9\-\s]{8,20}$")
    password: str = Field(min_length=8, max_length=128)
    gender: str | None = Field(default=None, max_length=30)
    preferred_hair_type: str | None = Field(default=None, max_length=50)
