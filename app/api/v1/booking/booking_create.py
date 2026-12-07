"""Create appointment booking endpoint."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.booking import BookingCreateRequest, BookingResponse
from app.services.booking_service import booking_manager
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    booking = booking_manager.create_booking(db=db, user=current_user, payload=payload)
    return booking_manager.serialize_booking(booking)
