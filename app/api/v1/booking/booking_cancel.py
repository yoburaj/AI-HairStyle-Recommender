"""Cancel booking endpoint."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.booking import BookingCancelRequest, BookingResponse
from app.services.booking_service import booking_manager
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: uuid.UUID,
    payload: BookingCancelRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    booking = booking_manager.cancel_booking(
        db=db, user=current_user, booking_id=booking_id, reason=payload.reason
    )
    return booking_manager.serialize_booking(booking)
