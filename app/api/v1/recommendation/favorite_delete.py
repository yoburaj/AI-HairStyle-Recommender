"""Remove a hairstyle from customer's favourites."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.favorite_hairstyle import FavoriteHairstyle
from app.models.user import User
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.delete("/favorites/{hairstyle_id}", status_code=status.HTTP_200_OK)
def remove_favorite_hairstyle(
    hairstyle_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    fav = db.scalar(
        select(FavoriteHairstyle).where(
            FavoriteHairstyle.user_id == current_user.id,
            FavoriteHairstyle.hairstyle_id == hairstyle_id,
        )
    )
    if not fav:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Favourite hairstyle not found.")
    db.delete(fav)
    db.commit()
    return {"message": "Hairstyle removed from favourites."}
