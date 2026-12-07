"""Submit review for a completed appointment."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.barber import Barber
from app.models.booking import Booking
from app.models.enums import BookingStatus
from app.models.review import Review
from app.models.user import User
from app.schema.review import ReviewCreateRequest, ReviewResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


def serialize_review(review: Review) -> ReviewResponse:
    return ReviewResponse(
        id=review.id,
        booking_id=review.booking_id,
        user_id=review.user_id,
        customer_name=review.user.full_name if review.user else None,
        barber_id=review.barber_id,
        barber_name=review.barber.full_name if review.barber else None,
        rating=review.rating,
        hairstyle_satisfaction_rating=review.hairstyle_satisfaction_rating,
        comment=review.comment,
        is_published=review.is_published,
        created_at=review.created_at,
    )


@router.post("", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def submit_review(
    payload: ReviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReviewResponse:
    booking = db.scalar(
        select(Booking).where(Booking.id == payload.booking_id, Booking.user_id == current_user.id)
    )
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found.")
    if booking.status != BookingStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only completed appointments can be reviewed.",
        )

    existing = db.scalar(select(Review).where(Review.booking_id == booking.id))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A review has already been submitted for this appointment.",
        )

    review = Review(
        booking_id=booking.id,
        user_id=current_user.id,
        barber_id=booking.barber_id,
        rating=payload.rating,
        hairstyle_satisfaction_rating=payload.hairstyle_satisfaction_rating,
        comment=payload.comment,
        is_published=True,
    )
    db.add(review)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Review already exists.") from exc

    avg_rating, total_reviews = db.execute(
        select(func.coalesce(func.avg(Review.rating), 0), func.count(Review.id)).where(
            Review.barber_id == booking.barber_id,
            Review.is_published.is_(True),
            Review.deleted_at.is_(None),
        )
    ).one()
    barber = db.scalar(select(Barber).where(Barber.id == booking.barber_id))
    if barber:
        barber.average_rating = round(float(avg_rating), 2)
        barber.total_reviews = int(total_reviews)

    db.commit()
    loaded = db.scalar(
        select(Review)
        .options(joinedload(Review.user), joinedload(Review.barber))
        .where(Review.id == review.id)
    )
    return serialize_review(loaded)
