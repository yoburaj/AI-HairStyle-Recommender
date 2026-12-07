"""Pydantic schemas for Module 8: Razorpay Payments, Refunds & Receipts."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PaymentMethodType, PaymentStatus, RefundStatus


class CreatePaymentOrderRequest(BaseModel):
    booking_id: uuid.UUID


class CreatePaymentOrderResponse(BaseModel):
    payment_id: uuid.UUID
    booking_id: uuid.UUID
    razorpay_order_id: str
    razorpay_key_id: str
    amount_paise: int
    amount_inr: Decimal
    currency: str
    receipt_number: str
    customer_name: str
    customer_email: str
    customer_phone: str | None


class VerifyPaymentRequest(BaseModel):
    booking_id: uuid.UUID
    razorpay_order_id: str = Field(min_length=5, max_length=100)
    razorpay_payment_id: str = Field(min_length=5, max_length=100)
    razorpay_signature: str = Field(min_length=16)
    payment_method: PaymentMethodType | None = None


class RecordPaymentFailureRequest(BaseModel):
    razorpay_order_id: str = Field(min_length=5, max_length=100)
    razorpay_payment_id: str | None = None
    failure_code: str | None = Field(default=None, max_length=100)
    failure_reason: str = Field(min_length=2, max_length=500)


class RefundCreateRequest(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, description="Partial refund amount; omit for full refund")
    reason: str = Field(min_length=3, max_length=500)


class RefundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    payment_id: uuid.UUID
    booking_id: uuid.UUID
    razorpay_refund_id: str | None
    amount: Decimal
    currency: str
    reason: str
    status: RefundStatus
    processed_at: datetime.datetime | None
    created_at: datetime.datetime


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    booking_id: uuid.UUID
    user_id: uuid.UUID
    razorpay_order_id: str
    razorpay_payment_id: str | None
    signature_verified: bool
    amount: Decimal
    currency: str
    payment_method: PaymentMethodType | None
    status: PaymentStatus
    receipt_number: str
    failure_code: str | None
    failure_reason: str | None
    paid_at: datetime.datetime | None
    created_at: datetime.datetime


class PaymentReceiptResponse(BaseModel):
    receipt_number: str
    booking_reference: str
    booking_status: str
    customer_name: str
    customer_email: str
    barber_name: str
    hairstyle_name: str | None
    booking_start: datetime.datetime
    booking_end: datetime.datetime
    line_items: list[dict[str, Any]]
    subtotal_amount: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    currency: str
    razorpay_order_id: str
    razorpay_payment_id: str | None
    payment_method: PaymentMethodType | None
    payment_status: PaymentStatus
    paid_at: datetime.datetime | None
