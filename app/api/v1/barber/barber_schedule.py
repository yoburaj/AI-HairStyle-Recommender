"""Get barber weekly & override schedule."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.barber import Barber
from app.schema.barber import BarberAvailabilityResponse

router = APIRouter()


@router.get("/{barber_id}/schedule", response_model=list[BarberAvailabilityResponse])
def get_barber_schedule(barber_id: uuid.UUID, db: Session = Depends(get_db)) -> list[BarberAvailabilityResponse]:
    barber = db.scalar(select(Barber).where(Barber.id == barber_id, Barber.deleted_at.is_(None)))
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")
    return [BarberAvailabilityResponse.model_validate(a) for a in barber.availabilities]
