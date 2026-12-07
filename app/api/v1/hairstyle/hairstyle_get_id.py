"""Get single hairstyle detail."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.hairstyle import Hairstyle
from app.schema.hairstyle import HairstyleResponse

router = APIRouter()


@router.get("/{hairstyle_id}", response_model=HairstyleResponse)
def get_hairstyle(hairstyle_id: uuid.UUID, db: Session = Depends(get_db)) -> HairstyleResponse:
    row = db.scalar(
        select(Hairstyle).where(
            Hairstyle.id == hairstyle_id,
            Hairstyle.is_active.is_(True),
            Hairstyle.deleted_at.is_(None),
        )
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hairstyle not found.")
    return HairstyleResponse.model_validate(row)
