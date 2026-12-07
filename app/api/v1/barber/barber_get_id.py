"""Get single barber profile."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.barber import Barber
from app.schema.barber import BarberResponse

router = APIRouter()


@router.get("/{barber_id}", response_model=BarberResponse)
def get_barber_profile(barber_id: uuid.UUID, db: Session = Depends(get_db)) -> BarberResponse:
    barber = db.scalar(
        select(Barber).where(
            Barber.id == barber_id,
            Barber.is_active.is_(True),
            Barber.deleted_at.is_(None),
        )
    )
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")
    return BarberResponse.model_validate(barber)
