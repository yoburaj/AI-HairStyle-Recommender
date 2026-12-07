"""Razorpay order creation, HMAC verification, failure logging & webhook endpoints."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.database import get_db
from app.models.booking import Booking
from app.models.enums import BookingStatus, PaymentStatus
from app.models.payment import Payment
from app.models.user import User
from app.schema.payment import (
    CreatePaymentOrderRequest,
    CreatePaymentOrderResponse,
    PaymentResponse,
    RecordPaymentFailureRequest,
    VerifyPaymentRequest,
)
from app.services.payment_service import payment_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/create-order", response_model=CreatePaymentOrderResponse, status_code=status.HTTP_201_CREATED)
def create_razorpay_order(
    payload: CreatePaymentOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CreatePaymentOrderResponse:
    return payment_service.create_order(db=db, user=current_user, booking_id=payload.booking_id)


@router.post("/verify", response_model=PaymentResponse)
def verify_razorpay_payment(
    payload: VerifyPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentResponse:
    payment = payment_service.verify_and_confirm(db=db, user=current_user, payload=payload)
    return PaymentResponse.model_validate(payment)


@router.post("/failure", response_model=PaymentResponse)
def record_payment_failure(
    payload: RecordPaymentFailureRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentResponse:
    payment = payment_service.record_failure(db=db, user=current_user, payload=payload)
    return PaymentResponse.model_validate(payment)


@router.post("/webhook")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    settings = get_settings()
    if not settings.RAZORPAY_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Razorpay webhook secret is not configured.",
        )
    if not x_razorpay_signature:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing webhook signature header.")

    raw_body = await request.body()
    if not payment_service.verify_webhook_signature(
        body=raw_body,
        signature=x_razorpay_signature,
        webhook_secret=settings.RAZORPAY_WEBHOOK_SECRET,
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay webhook signature.")

    event = json.loads(raw_body.decode("utf-8"))
    event_name = event.get("event")
    entity = event.get("payload", {}).get("payment", {}).get("entity", {})
    order_id = entity.get("order_id")

    if order_id:
        payment = db.scalar(select(Payment).where(Payment.razorpay_order_id == order_id))
        if payment:
            payment.gateway_payload = event
            if event_name == "payment.captured" and payment.status != PaymentStatus.CAPTURED:
                payment.razorpay_payment_id = entity.get("id") or payment.razorpay_payment_id
                payment.status = PaymentStatus.CAPTURED
                payment.signature_verified = True
                payment.paid_at = datetime.now(timezone.utc)
                booking = db.scalar(select(Booking).where(Booking.id == payment.booking_id))
                if booking and booking.status == BookingStatus.PENDING:
                    booking.status = BookingStatus.CONFIRMED
            elif event_name == "payment.failed" and payment.status != PaymentStatus.CAPTURED:
                payment.status = PaymentStatus.FAILED
                payment.failure_code = entity.get("error_code")
                payment.failure_reason = entity.get("error_description")
            db.commit()

    return {"status": "ok"}
