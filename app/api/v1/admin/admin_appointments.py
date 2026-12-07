"""Admin appointments listing & status update endpoints."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.booking import Booking
from app.models.enums import BookingStatus
from app.schema.admin import AdminBookingStatusUpdateRequest
from app.schema.booking import BookingResponse
from app.services.booking_service import booking_manager

router = APIRouter()


@router.get("/appointments", response_model=list[BookingResponse])
def admin_list_appointments(db: Session = Depends(get_db)) -> list[BookingResponse]:
    rows = list(
        db.scalars(
            select(Booking)
            .options(
                joinedload(Booking.barber),
                joinedload(Booking.hairstyle),
                joinedload(Booking.booking_services),
            )
            .order_by(Booking.booking_start.desc())
        ).unique().all()
    )
    return [booking_manager.serialize_booking(b) for b in rows]


@router.patch("/appointments/{booking_id}/status", response_model=BookingResponse)
def admin_update_booking_status(
    booking_id: uuid.UUID,
    payload: AdminBookingStatusUpdateRequest,
    db: Session = Depends(get_db),
) -> BookingResponse:
    booking = db.scalar(select(Booking).where(Booking.id == booking_id))
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
    booking.status = payload.status
    if payload.status == BookingStatus.CANCELLED:
        booking.cancellation_reason = payload.cancellation_reason or "Cancelled by administrator"
        booking.cancelled_at = datetime.now(timezone.utc)
    db.commit()
    loaded = booking_manager.get_booking_with_relations(db, booking.id)
    return booking_manager.serialize_booking(loaded)
