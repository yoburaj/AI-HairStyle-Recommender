"""List customer's submitted review history."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.v1.review.review_create import serialize_review
from app.database.database import get_db
from app.models.review import Review
from app.models.user import User
from app.schema.review import ReviewResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/my", response_model=list[ReviewResponse])
def list_my_reviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ReviewResponse]:
    rows = list(
        db.scalars(
            select(Review)
            .options(joinedload(Review.user), joinedload(Review.barber))
            .where(Review.user_id == current_user.id, Review.deleted_at.is_(None))
            .order_by(Review.created_at.desc())
        ).all()
    )
    return [serialize_review(r) for r in rows]
