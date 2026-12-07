"""Compute conflict-free available slots for a barber on a given date."""

import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.database import get_db
from app.models.barber import Barber
from app.schema.barber import BarberSlotsResponse
from app.services.availability_service import availability_service

router = APIRouter()


@router.get("/{barber_id}/slots", response_model=BarberSlotsResponse)
def get_available_slots(
    barber_id: uuid.UUID,
    booking_date: datetime.date = Query(...),
    duration_minutes: int = Query(default=30, ge=15, le=240),
    db: Session = Depends(get_db),
) -> BarberSlotsResponse:
    settings = get_settings()
    barber = db.scalar(
        select(Barber).where(
            Barber.id == barber_id,
            Barber.is_active.is_(True),
            Barber.deleted_at.is_(None),
        )
    )
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")

    slots = availability_service.list_slots_for_date(
        db=db,
        barber=barber,
        target_date=booking_date,
        duration_minutes=duration_minutes,
    )
    return BarberSlotsResponse(
        barber_id=barber.id,
        barber_name=barber.full_name,
        booking_date=booking_date,
        duration_minutes=duration_minutes,
        timezone=settings.SHOP_TIMEZONE,
        slots=slots,
    )
