"""Reschedule booking endpoint."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.booking import BookingRescheduleRequest, BookingResponse
from app.services.booking_service import booking_manager
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.put("/{booking_id}/reschedule", response_model=BookingResponse)
def reschedule_booking(
    booking_id: uuid.UUID,
    payload: BookingRescheduleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    booking = booking_manager.reschedule_booking(
        db=db, user=current_user, booking_id=booking_id, payload=payload
    )
    return booking_manager.serialize_booking(booking)
