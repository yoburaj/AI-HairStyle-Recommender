"""Get booking detail by ID."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.booking import BookingResponse
from app.services.booking_service import booking_manager
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking_detail(
    booking_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    booking = booking_manager.get_booking_with_relations(db, booking_id)
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return booking_manager.serialize_booking(booking)
