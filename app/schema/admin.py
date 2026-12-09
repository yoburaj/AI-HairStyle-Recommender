"""Pydantic schemas for Module 10: Admin Dashboard."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field

from app.models.enums import (
    BookingStatus,
    FaceShapeType,
    HairLengthType,
    HairstyleCategory,
    UserRole,
)


class AdminUserUpdateRequest(BaseModel):
    is_active: bool | None = None
    role: UserRole | None = None


class AdminServiceCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=3, max_length=1000)
    price: Decimal = Field(ge=0)
    duration_minutes: int = Field(gt=0, le=300)
    category: str = Field(default="grooming", max_length=60)
    is_active: bool = True
    display_order: int = 0


class AdminServiceUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, min_length=3, max_length=1000)
    price: Decimal | None = Field(default=None, ge=0)
    duration_minutes: int | None = Field(default=None, gt=0, le=300)
    category: str | None = Field(default=None, max_length=60)
    is_active: bool | None = None
    display_order: int | None = None


class AdminHairstyleCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    slug: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=5)
    image_s3_key: str = Field(default="hairstyles/catalog-default.jpg")
    image_url: str = Field(min_length=5)
    suitable_face_shapes: list[FaceShapeType] = Field(min_length=1)
    suitable_hair_types: list[str] = Field(min_length=1)
    hair_length: HairLengthType
    category: HairstyleCategory
    maintenance_level: str = Field(default="medium", pattern="^(low|medium|high)$")
    is_trending: bool = False
    is_active: bool = True


class AdminHairstyleUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    image_url: str | None = None
    suitable_face_shapes: list[FaceShapeType] | None = None
    suitable_hair_types: list[str] | None = None
    hair_length: HairLengthType | None = None
    category: HairstyleCategory | None = None
    maintenance_level: str | None = Field(default=None, pattern="^(low|medium|high)$")
    is_trending: bool | None = None
    is_active: bool | None = None


class AdminBarberCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str | None = None
    phone: str = Field(min_length=8, max_length=20)
    bio: str | None = None
    experience_years: int = Field(ge=0, le=60)
    specializations: list[str] = Field(default_factory=list)
    profile_image_url: str | None = None
    is_active: bool = True


class AdminBarberUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: str | None = None
    phone: str | None = Field(default=None, min_length=8, max_length=20)
    bio: str | None = None
    experience_years: int | None = Field(default=None, ge=0, le=60)
    specializations: list[str] | None = None
    profile_image_url: str | None = None
    is_active: bool | None = None


class AdminBarberAvailabilityRequest(BaseModel):
    day_of_week: int | None = Field(default=None, ge=0, le=6)
    specific_date: datetime.date | None = None
    start_time: datetime.time | None = None
    end_time: datetime.time | None = None
    is_available: bool = True
    notes: str | None = Field(default=None, max_length=255)


class AdminBookingStatusUpdateRequest(BaseModel):
    status: BookingStatus
    cancellation_reason: str | None = None


class AdminRecommendationUpdateRequest(BaseModel):
    match_score: Decimal | None = Field(default=None, ge=0, le=100)
    explanation: str | None = Field(default=None, min_length=5)


class AdminOverviewReportResponse(BaseModel):
    total_users: int
    total_barbers: int
    total_bookings: int
    confirmed_bookings: int
    completed_bookings: int
    cancelled_bookings: int
    total_revenue_inr: Decimal
    total_refunded_inr: Decimal
    total_face_analyses: int
    bookings_by_status: dict[str, int]
    face_shape_distribution: dict[str, int]
    top_services: list[dict[str, Any]]
    top_hairstyles: list[dict[str, Any]]
