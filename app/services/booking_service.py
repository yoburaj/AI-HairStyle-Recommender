"""Appointment booking service with transactional double-booking protection & price snapshotting."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.models.barber import Barber
from app.models.booking import Booking
from app.models.booking_service import BookingService as BookingServiceModel
from app.models.enums import BookingStatus, PaymentModeType
from app.models.face_analysis import FaceAnalysis
from app.models.hairstyle import Hairstyle
from app.models.service import Service
from app.models.user import User
from app.schema.booking import BookingCreateRequest, BookingRescheduleRequest, BookingResponse, BookingServiceItemResponse
from app.services.availability_service import availability_service
from app.services.notification_service import notification_service
from app.utils.generate_id import generate_booking_reference


class BookingManager:
    """Handles booking lifecycle: dynamic quote, creation, confirmation, reschedule, cancellation."""

    @staticmethod
    def serialize_booking(booking: Booking) -> BookingResponse:
        return BookingResponse(
            id=booking.id,
            booking_reference=booking.booking_reference,
            user_id=booking.user_id,
            barber_id=booking.barber_id,
            barber_name=booking.barber.full_name if booking.barber else None,
            hairstyle_id=booking.hairstyle_id,
            hairstyle_name=booking.hairstyle.name if booking.hairstyle else None,
            face_analysis_id=booking.face_analysis_id,
            booking_date=booking.booking_date,
            booking_start=booking.booking_start,
            booking_end=booking.booking_end,
            total_duration_minutes=booking.total_duration_minutes,
            subtotal_amount=booking.subtotal_amount,
            discount_amount=booking.discount_amount,
            tax_amount=booking.tax_amount,
            total_amount=booking.total_amount,
            currency=booking.currency,
            payment_mode=booking.payment_mode,
            status=booking.status,
            customer_notes=booking.customer_notes,
            cancellation_reason=booking.cancellation_reason,
            cancelled_at=booking.cancelled_at,
            created_at=booking.created_at,
            booking_services=[
                BookingServiceItemResponse.model_validate(item) for item in booking.booking_services
            ],
        )

    def create_booking(self, db: Session, user: User, payload: BookingCreateRequest) -> Booking:
        settings = get_settings()
        tz = ZoneInfo(settings.SHOP_TIMEZONE)

        if payload.payment_mode == PaymentModeType.PAY_LATER and not settings.ALLOW_PAY_LATER:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Pay-later option is currently disabled. Online payment is required.",
            )

        unique_service_ids = list(dict.fromkeys(payload.service_ids))
        services = list(
            db.scalars(
                select(Service).where(
                    Service.id.in_(unique_service_ids),
                    Service.is_active.is_(True),
                    Service.deleted_at.is_(None),
                )
            ).all()
        )
        if len(services) != len(unique_service_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more selected services are invalid or unavailable.",
            )

        barber = db.scalar(
            select(Barber)
            .where(Barber.id == payload.barber_id, Barber.is_active.is_(True), Barber.deleted_at.is_(None))
            .with_for_update()
        )
        if not barber:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected barber not found.")

        if payload.hairstyle_id is not None:
            style = db.scalar(
                select(Hairstyle).where(
                    Hairstyle.id == payload.hairstyle_id,
                    Hairstyle.is_active.is_(True),
                    Hairstyle.deleted_at.is_(None),
                )
            )
            if not style:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected hairstyle not found.")

        if payload.face_analysis_id is not None:
            analysis = db.scalar(
                select(FaceAnalysis).where(
                    FaceAnalysis.id == payload.face_analysis_id,
                    FaceAnalysis.user_id == user.id,
                    FaceAnalysis.deleted_at.is_(None),
                )
            )
            if not analysis:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face analysis not found.")

        total_duration = sum(s.duration_minutes for s in services)
        subtotal = sum((s.price for s in services), Decimal("0.00"))
        discount = Decimal("0.00")
        tax = Decimal("0.00")
        total_amount = subtotal - discount + tax

        start_dt = payload.booking_start
        if start_dt.tzinfo is None:
            start_dt = start_dt.replace(tzinfo=tz)
        start_utc = start_dt.astimezone(timezone.utc)
        end_utc = start_utc + timedelta(minutes=total_duration)
        local_date = start_dt.astimezone(tz).date()

        availability_service.ensure_slot_available(db, barber, start_utc, end_utc)

        initial_status = (
            BookingStatus.CONFIRMED
            if payload.payment_mode == PaymentModeType.PAY_LATER
            else BookingStatus.PENDING
        )

        booking = Booking(
            booking_reference=generate_booking_reference(local_date.strftime("%Y%m%d")),
            user_id=user.id,
            barber_id=barber.id,
            hairstyle_id=payload.hairstyle_id,
            face_analysis_id=payload.face_analysis_id,
            booking_date=local_date,
            booking_start=start_utc,
            booking_end=end_utc,
            total_duration_minutes=total_duration,
            subtotal_amount=subtotal,
            discount_amount=discount,
            tax_amount=tax,
            total_amount=total_amount,
            currency="INR",
            payment_mode=payload.payment_mode,
            status=initial_status,
            customer_notes=payload.customer_notes,
        )
        db.add(booking)
        db.flush()

        for svc in services:
            db.add(
                BookingServiceModel(
                    booking_id=booking.id,
                    service_id=svc.id,
                    service_name_snapshot=svc.name,
                    service_price=svc.price,
                    duration_minutes=svc.duration_minutes,
                    quantity=1,
                )
            )

        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This time slot was just booked by another customer. Please pick another slot.",
            ) from exc

        loaded = self.get_booking_with_relations(db, booking.id)
        if loaded.status == BookingStatus.CONFIRMED:
            notification_service.send_booking_confirmation(user=user, booking=loaded, barber=barber)
        return loaded

    def reschedule_booking(
        self,
        db: Session,
        user: User,
        booking_id: uuid.UUID,
        payload: BookingRescheduleRequest,
    ) -> Booking:
        settings = get_settings()
        tz = ZoneInfo(settings.SHOP_TIMEZONE)

        booking = db.scalar(
            select(Booking)
            .where(Booking.id == booking_id, Booking.user_id == user.id)
            .with_for_update()
        )
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")

        if booking.status not in (BookingStatus.PENDING, BookingStatus.CONFIRMED):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot reschedule a booking with status '{booking.status.value}'.",
            )

        target_barber_id = payload.barber_id or booking.barber_id
        barber = db.scalar(
            select(Barber)
            .where(Barber.id == target_barber_id, Barber.is_active.is_(True), Barber.deleted_at.is_(None))
            .with_for_update()
        )
        if not barber:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target barber not found.")

        start_dt = payload.new_booking_start
        if start_dt.tzinfo is None:
            start_dt = start_dt.replace(tzinfo=tz)
        start_utc = start_dt.astimezone(timezone.utc)
        end_utc = start_utc + timedelta(minutes=booking.total_duration_minutes)

        availability_service.ensure_slot_available(
            db, barber, start_utc, end_utc, exclude_booking_id=booking.id
        )

        booking.barber_id = barber.id
        booking.booking_date = start_dt.astimezone(tz).date()
        booking.booking_start = start_utc
        booking.booking_end = end_utc

        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Requested reschedule slot conflicts with an existing appointment.",
            ) from exc

        loaded = self.get_booking_with_relations(db, booking.id)
        notification_service.send_reschedule_notice(user=user, booking=loaded, barber=barber)
        return loaded

    def cancel_booking(self, db: Session, user: User, booking_id: uuid.UUID, reason: str) -> Booking:
        booking = db.scalar(
            select(Booking)
            .where(Booking.id == booking_id, Booking.user_id == user.id)
            .with_for_update()
        )
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")

        if booking.status in (BookingStatus.COMPLETED, BookingStatus.CANCELLED):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Booking is already '{booking.status.value}'.",
            )

        booking.status = BookingStatus.CANCELLED
        booking.cancellation_reason = reason.strip()
        booking.cancelled_at = datetime.now(timezone.utc)
        db.commit()
        return self.get_booking_with_relations(db, booking.id)

    @staticmethod
    def get_booking_with_relations(db: Session, booking_id: uuid.UUID) -> Booking:
        booking = db.scalar(
            select(Booking)
            .options(
                joinedload(Booking.barber),
                joinedload(Booking.hairstyle),
                joinedload(Booking.booking_services),
            )
            .where(Booking.id == booking_id)
        )
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
        return booking


booking_manager = BookingManager()
