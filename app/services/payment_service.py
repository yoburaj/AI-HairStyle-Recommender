"""Razorpay payment order creation, HMAC-SHA256 signature verification, webhooks & refunds."""

from __future__ import annotations

import hashlib
import hmac
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.razorpay_config import get_razorpay_client
from app.models.barber import Barber
from app.models.booking import Booking
from app.models.enums import BookingStatus, PaymentModeType, PaymentStatus, RefundStatus
from app.models.payment import Payment
from app.models.refund import Refund
from app.models.user import User
from app.schema.payment import (
    CreatePaymentOrderResponse,
    RecordPaymentFailureRequest,
    RefundCreateRequest,
    VerifyPaymentRequest,
)
from app.services.availability_service import availability_service
from app.services.notification_service import notification_service
from app.utils.generate_id import generate_receipt_number


class PaymentService:
    """Production Razorpay integration with strict backend HMAC verification."""

    @staticmethod
    def verify_hmac_signature(
        *,
        order_id: str,
        payment_id: str,
        signature: str,
        key_secret: str,
    ) -> bool:
        message = f"{order_id}|{payment_id}".encode("utf-8")
        expected = hmac.new(key_secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    @staticmethod
    def verify_webhook_signature(*, body: bytes, signature: str, webhook_secret: str) -> bool:
        expected = hmac.new(webhook_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    def create_order(self, db: Session, user: User, booking_id: uuid.UUID) -> CreatePaymentOrderResponse:
        client, key_id, _ = get_razorpay_client()

        booking = db.scalar(
            select(Booking).where(Booking.id == booking_id, Booking.user_id == user.id)
        )
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
        if booking.payment_mode != PaymentModeType.ONLINE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This booking uses pay-later mode and does not require an online order.",
            )
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot create payment order for booking in '{booking.status.value}' status.",
            )
        if booking.total_amount <= Decimal("0.00"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking total amount must be greater than zero.",
            )

        amount_paise = int((booking.total_amount * Decimal("100")).quantize(Decimal("1")))
        receipt_number = generate_receipt_number()

        try:
            order = client.order.create(
                {
                    "amount": amount_paise,
                    "currency": booking.currency,
                    "receipt": receipt_number,
                    "payment_capture": 1,
                    "notes": {
                        "booking_id": str(booking.id),
                        "booking_reference": booking.booking_reference,
                        "user_id": str(user.id),
                    },
                }
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to create Razorpay order: {exc}",
            ) from exc

        payment = Payment(
            booking_id=booking.id,
            user_id=user.id,
            razorpay_order_id=order["id"],
            amount=booking.total_amount,
            currency=booking.currency,
            status=PaymentStatus.CREATED,
            receipt_number=receipt_number,
            gateway_payload=order,
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)

        return CreatePaymentOrderResponse(
            payment_id=payment.id,
            booking_id=booking.id,
            razorpay_order_id=order["id"],
            razorpay_key_id=key_id,
            amount_paise=amount_paise,
            amount_inr=booking.total_amount,
            currency=booking.currency,
            receipt_number=receipt_number,
            customer_name=user.full_name,
            customer_email=user.email,
            customer_phone=user.phone,
        )

    def verify_and_confirm(self, db: Session, user: User, payload: VerifyPaymentRequest) -> Payment:
        _, _, key_secret = get_razorpay_client()

        payment = db.scalar(
            select(Payment)
            .where(
                Payment.razorpay_order_id == payload.razorpay_order_id,
                Payment.booking_id == payload.booking_id,
                Payment.user_id == user.id,
            )
            .with_for_update()
        )
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment order not found.")

        if payment.status == PaymentStatus.CAPTURED and payment.signature_verified:
            return payment

        is_valid = self.verify_hmac_signature(
            order_id=payload.razorpay_order_id,
            payment_id=payload.razorpay_payment_id,
            signature=payload.razorpay_signature,
            key_secret=key_secret,
        )
        if not is_valid:
            payment.razorpay_payment_id = payload.razorpay_payment_id
            payment.razorpay_signature = payload.razorpay_signature
            payment.signature_verified = False
            payment.status = PaymentStatus.FAILED
            payment.failure_code = "SIGNATURE_MISMATCH"
            payment.failure_reason = "Razorpay HMAC-SHA256 signature verification failed."
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment signature verification failed. Booking cannot be confirmed.",
            )

        booking = db.scalar(select(Booking).where(Booking.id == payment.booking_id).with_for_update())
        barber = db.scalar(select(Barber).where(Barber.id == booking.barber_id).with_for_update())

        try:
            availability_service.ensure_slot_available(
                db, barber, booking.booking_start, booking.booking_end, exclude_booking_id=booking.id
            )
        except HTTPException:
            payment.razorpay_payment_id = payload.razorpay_payment_id
            payment.razorpay_signature = payload.razorpay_signature
            payment.signature_verified = True
            payment.payment_method = payload.payment_method
            payment.status = PaymentStatus.CAPTURED
            payment.paid_at = datetime.now(timezone.utc)
            payment.failure_code = "SLOT_CONFLICT_AFTER_PAYMENT"
            payment.failure_reason = "Slot became unavailable before confirmation; eligible for immediate refund."
            booking.status = BookingStatus.CANCELLED
            booking.cancellation_reason = "Slot conflict detected at payment confirmation; refund required."
            booking.cancelled_at = datetime.now(timezone.utc)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Slot was booked by another customer during checkout. Your payment is recorded for immediate refund.",
            )

        payment.razorpay_payment_id = payload.razorpay_payment_id
        payment.razorpay_signature = payload.razorpay_signature
        payment.signature_verified = True
        payment.payment_method = payload.payment_method
        payment.status = PaymentStatus.CAPTURED
        payment.paid_at = datetime.now(timezone.utc)
        booking.status = BookingStatus.CONFIRMED

        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Double booking prevented by database constraint.",
            ) from exc

        db.refresh(payment)
        notification_service.send_booking_confirmation(user=user, booking=booking, barber=barber)
        return payment

    def record_failure(self, db: Session, user: User, payload: RecordPaymentFailureRequest) -> Payment:
        payment = db.scalar(
            select(Payment).where(
                Payment.razorpay_order_id == payload.razorpay_order_id,
                Payment.user_id == user.id,
            )
        )
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment order not found.")
        if payment.status == PaymentStatus.CAPTURED:
            return payment

        payment.razorpay_payment_id = payload.razorpay_payment_id or payment.razorpay_payment_id
        payment.status = PaymentStatus.FAILED
        payment.failure_code = payload.failure_code
        payment.failure_reason = payload.failure_reason
        db.commit()
        db.refresh(payment)
        return payment

    def initiate_refund(
        self,
        db: Session,
        payment_id: uuid.UUID,
        payload: RefundCreateRequest,
        requester: User,
        is_admin: bool = False,
    ) -> Refund:
        client, _, _ = get_razorpay_client()

        query = select(Payment).where(Payment.id == payment_id)
        if not is_admin:
            query = query.where(Payment.user_id == requester.id)

        payment = db.scalar(query.with_for_update())
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found.")
        if payment.status not in (PaymentStatus.CAPTURED, PaymentStatus.PARTIALLY_REFUNDED):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot refund a payment with status '{payment.status.value}'.",
            )
        if not payment.razorpay_payment_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing Razorpay payment ID for refund.",
            )

        existing_refunded = sum(
            (r.amount for r in payment.refunds if r.status == RefundStatus.PROCESSED),
            Decimal("0.00"),
        )
        remaining_refundable = payment.amount - existing_refunded
        refund_amount = payload.amount or remaining_refundable

        if refund_amount <= Decimal("0.00") or refund_amount > remaining_refundable:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Refund amount exceeds remaining refundable balance (₹{remaining_refundable}).",
            )

        amount_paise = int((refund_amount * Decimal("100")).quantize(Decimal("1")))
        try:
            rp_refund = client.payment.refund(
                payment.razorpay_payment_id,
                {"amount": amount_paise, "notes": {"reason": payload.reason}},
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Razorpay refund failed: {exc}",
            ) from exc

        refund = Refund(
            payment_id=payment.id,
            booking_id=payment.booking_id,
            razorpay_refund_id=rp_refund.get("id"),
            amount=refund_amount,
            currency=payment.currency,
            reason=payload.reason.strip(),
            status=RefundStatus.PROCESSED if rp_refund.get("status") == "processed" else RefundStatus.PENDING,
            gateway_payload=rp_refund,
            processed_at=datetime.now(timezone.utc) if rp_refund.get("status") == "processed" else None,
        )
        db.add(refund)

        total_refunded = existing_refunded + refund_amount
        payment.status = (
            PaymentStatus.REFUNDED
            if total_refunded >= payment.amount
            else PaymentStatus.PARTIALLY_REFUNDED
        )

        booking = db.scalar(select(Booking).where(Booking.id == payment.booking_id))
        if booking and payment.status == PaymentStatus.REFUNDED and booking.status != BookingStatus.CANCELLED:
            booking.status = BookingStatus.CANCELLED
            booking.cancellation_reason = payload.reason.strip()
            booking.cancelled_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(refund)
        return refund


payment_service = PaymentService()
