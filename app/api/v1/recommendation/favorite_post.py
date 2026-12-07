"""Save a hairstyle to customer's favourites."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.favorite_hairstyle import FavoriteHairstyle
from app.models.hairstyle import Hairstyle
from app.models.user import User
from app.schema.recommendation import FavoriteCreateRequest, FavoriteHairstyleResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post(
    "/favorites/{hairstyle_id}",
    response_model=FavoriteHairstyleResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_favorite_hairstyle(
    hairstyle_id: uuid.UUID,
    payload: FavoriteCreateRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FavoriteHairstyleResponse:
    hairstyle = db.scalar(
        select(Hairstyle).where(
            Hairstyle.id == hairstyle_id,
            Hairstyle.is_active.is_(True),
            Hairstyle.deleted_at.is_(None),
        )
    )
    if not hairstyle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hairstyle not found.")

    existing = db.scalar(
        select(FavoriteHairstyle)
        .options(joinedload(FavoriteHairstyle.hairstyle))
        .where(
            FavoriteHairstyle.user_id == current_user.id,
            FavoriteHairstyle.hairstyle_id == hairstyle_id,
        )
    )
    if existing:
        if payload and payload.notes is not None:
            existing.notes = payload.notes
            db.commit()
            db.refresh(existing)
        return FavoriteHairstyleResponse.model_validate(existing)

    fav = FavoriteHairstyle(
        user_id=current_user.id,
        hairstyle_id=hairstyle_id,
        face_analysis_id=payload.face_analysis_id if payload else None,
        notes=payload.notes if payload else None,
    )
    db.add(fav)
    db.commit()
    fav_loaded = db.scalar(
        select(FavoriteHairstyle)
        .options(joinedload(FavoriteHairstyle.hairstyle))
        .where(FavoriteHairstyle.id == fav.id)
    )
    return FavoriteHairstyleResponse.model_validate(fav_loaded)
