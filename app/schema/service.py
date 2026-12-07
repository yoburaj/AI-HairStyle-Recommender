"""Pydantic schemas for Module 5: Grooming Services & Price Quotes."""

from __future__ import annotations

import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ServiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    price: Decimal
    currency: str
    duration_minutes: int
    category: str
    is_active: bool
    display_order: int


class ServiceQuoteRequest(BaseModel):
    service_ids: list[uuid.UUID] = Field(min_length=1)


class ServiceQuoteLineItem(BaseModel):
    service_id: uuid.UUID
    name: str
    unit_price: Decimal
    duration_minutes: int
    quantity: int = 1
    line_total: Decimal


class ServiceQuoteResponse(BaseModel):
    items: list[ServiceQuoteLineItem]
    subtotal_amount: Decimal
    total_duration_minutes: int
    currency: str = "INR"
