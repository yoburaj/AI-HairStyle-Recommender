"""List customer's booking history."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.schema.booking import BookingResponse
from app.services.booking_service import booking_manager
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/my", response_model=list[BookingResponse])
def list_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BookingResponse]:
    rows = list(
        db.scalars(
            select(Booking)
            .options(
                joinedload(Booking.barber),
                joinedload(Booking.hairstyle),
                joinedload(Booking.booking_services),
            )
            .where(Booking.user_id == current_user.id)
            .order_by(Booking.created_at.desc())
        ).unique().all()
    )
    return [booking_manager.serialize_booking(row) for row in rows]
