"""Payment transaction history, refunds & receipt generation endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.booking import Booking
from app.models.enums import PaymentStatus, UserRole
from app.models.payment import Payment
from app.models.user import User
from app.schema.payment import (
    PaymentReceiptResponse,
    PaymentResponse,
    RefundCreateRequest,
    RefundResponse,
)
from app.services.payment_service import payment_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/{payment_id}/refund", response_model=RefundResponse, status_code=status.HTTP_201_CREATED)
def refund_payment(
    payment_id: uuid.UUID,
    payload: RefundCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RefundResponse:
    refund = payment_service.initiate_refund(
        db=db,
        payment_id=payment_id,
        payload=payload,
        requester=current_user,
        is_admin=(current_user.role == UserRole.ADMIN),
    )
    return RefundResponse.model_validate(refund)


@router.get("/my", response_model=list[PaymentResponse])
def list_my_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PaymentResponse]:
    rows = list(
        db.scalars(
            select(Payment)
            .where(Payment.user_id == current_user.id)
            .order_by(Payment.created_at.desc())
        ).all()
    )
    return [PaymentResponse.model_validate(r) for r in rows]


@router.get("/receipt/{booking_id}", response_model=PaymentReceiptResponse)
def get_payment_receipt(
    booking_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentReceiptResponse:
    booking = db.scalar(
        select(Booking)
        .options(
            joinedload(Booking.user),
            joinedload(Booking.barber),
            joinedload(Booking.hairstyle),
            joinedload(Booking.booking_services),
            joinedload(Booking.payments),
        )
        .where(Booking.id == booking_id)
    )
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
    if booking.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    paid_payment = next(
        (
            p
            for p in sorted(booking.payments, key=lambda x: x.created_at, reverse=True)
            if p.status in (PaymentStatus.CAPTURED, PaymentStatus.REFUNDED, PaymentStatus.PARTIALLY_REFUNDED)
        ),
        None,
    )
    if not paid_payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No completed payment found for this booking.",
        )

    return PaymentReceiptResponse(
        receipt_number=paid_payment.receipt_number,
        booking_reference=booking.booking_reference,
        booking_status=booking.status.value,
        customer_name=booking.user.full_name,
        customer_email=booking.user.email,
        barber_name=booking.barber.full_name,
        hairstyle_name=booking.hairstyle.name if booking.hairstyle else None,
        booking_start=booking.booking_start,
        booking_end=booking.booking_end,
        line_items=[
            {
                "service_name": item.service_name_snapshot,
                "unit_price": str(item.service_price),
                "duration_minutes": item.duration_minutes,
                "quantity": item.quantity,
                "line_total": str(item.line_total),
            }
            for item in booking.booking_services
        ],
        subtotal_amount=booking.subtotal_amount,
        discount_amount=booking.discount_amount,
        tax_amount=booking.tax_amount,
        total_amount=booking.total_amount,
        currency=booking.currency,
        razorpay_order_id=paid_payment.razorpay_order_id,
        razorpay_payment_id=paid_payment.razorpay_payment_id,
        payment_method=paid_payment.payment_method,
        payment_status=paid_payment.status,
        paid_at=paid_payment.paid_at,
    )
