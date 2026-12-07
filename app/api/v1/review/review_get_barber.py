"""List published reviews for a barber."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.v1.review.review_create import serialize_review
from app.database.database import get_db
from app.models.review import Review
from app.schema.review import ReviewResponse

router = APIRouter()


@router.get("/barber/{barber_id}", response_model=list[ReviewResponse])
def list_barber_reviews(barber_id: uuid.UUID, db: Session = Depends(get_db)) -> list[ReviewResponse]:
    rows = list(
        db.scalars(
            select(Review)
            .options(joinedload(Review.user), joinedload(Review.barber))
            .where(
                Review.barber_id == barber_id,
                Review.is_published.is_(True),
                Review.deleted_at.is_(None),
            )
            .order_by(Review.created_at.desc())
        ).all()
    )
    return [serialize_review(r) for r in rows]
