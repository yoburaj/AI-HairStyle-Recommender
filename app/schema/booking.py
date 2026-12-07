"""Pydantic schemas for Module 7: Appointment Booking."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import BookingStatus, PaymentModeType


class BookingCreateRequest(BaseModel):
    barber_id: uuid.UUID
    service_ids: list[uuid.UUID] = Field(min_length=1)
    booking_start: datetime.datetime
    hairstyle_id: uuid.UUID | None = None
    face_analysis_id: uuid.UUID | None = None
    payment_mode: PaymentModeType = PaymentModeType.ONLINE
    customer_notes: str | None = Field(default=None, max_length=1000)


class BookingRescheduleRequest(BaseModel):
    new_booking_start: datetime.datetime
    barber_id: uuid.UUID | None = None


class BookingCancelRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class BookingServiceItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    service_id: uuid.UUID
    service_name_snapshot: str
    service_price: Decimal
    duration_minutes: int
    quantity: int
    line_total: Decimal


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    booking_reference: str
    user_id: uuid.UUID
    barber_id: uuid.UUID
    barber_name: str | None = None
    hairstyle_id: uuid.UUID | None
    hairstyle_name: str | None = None
    face_analysis_id: uuid.UUID | None
    booking_date: datetime.date
    booking_start: datetime.datetime
    booking_end: datetime.datetime
    total_duration_minutes: int
    subtotal_amount: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    currency: str
    payment_mode: PaymentModeType
    status: BookingStatus
    customer_notes: str | None
    cancellation_reason: str | None
    cancelled_at: datetime.datetime | None
    created_at: datetime.datetime
    booking_services: list[BookingServiceItemResponse]
