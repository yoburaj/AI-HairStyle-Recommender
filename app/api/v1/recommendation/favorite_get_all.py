"""List saved favourite hairstyles."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.favorite_hairstyle import FavoriteHairstyle
from app.models.user import User
from app.schema.recommendation import FavoriteHairstyleResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/favorites/list", response_model=list[FavoriteHairstyleResponse])
def list_favorite_hairstyles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FavoriteHairstyleResponse]:
    rows = list(
        db.scalars(
            select(FavoriteHairstyle)
            .options(joinedload(FavoriteHairstyle.hairstyle))
            .where(FavoriteHairstyle.user_id == current_user.id)
            .order_by(FavoriteHairstyle.created_at.desc())
        ).all()
    )
    return [FavoriteHairstyleResponse.model_validate(r) for r in rows]
