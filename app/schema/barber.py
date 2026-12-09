"""Pydantic schemas for Module 6: Barber Selection & Availability."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class BarberAvailabilityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    barber_id: uuid.UUID
    day_of_week: int | None
    specific_date: datetime.date | None
    start_time: datetime.time | None
    end_time: datetime.time | None
    is_available: bool
    notes: str | None


class BarberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    bio: str | None
    experience_years: int
    specializations: list[str]
    profile_image_url: str | None
    average_rating: Decimal
    total_reviews: int
    is_active: bool


class AdminBarberResponse(BarberResponse):
    email: str | None = None
    phone: str


class TimeSlotResponse(BaseModel):
    start_time: datetime.datetime
    end_time: datetime.datetime
    display_label: str
    is_available: bool


class BarberSlotsResponse(BaseModel):
    barber_id: uuid.UUID
    barber_name: str
    booking_date: datetime.date
    duration_minutes: int
    timezone: str
    slots: list[TimeSlotResponse]
