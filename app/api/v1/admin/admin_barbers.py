"""Admin individual barber & schedule management endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.barber import Barber
from app.models.barber_availability import BarberAvailability
from app.schema.admin import (
    AdminBarberAvailabilityRequest,
    AdminBarberCreateRequest,
    AdminBarberUpdateRequest,
)
from app.schema.barber import BarberAvailabilityResponse, BarberResponse

router = APIRouter()


@router.get("/barbers", response_model=list[BarberResponse])
def admin_list_barbers(db: Session = Depends(get_db)) -> list[BarberResponse]:
    rows = list(
        db.scalars(
            select(Barber).where(Barber.deleted_at.is_(None)).order_by(Barber.full_name.asc())
        ).all()
    )
    return [BarberResponse.model_validate(b) for b in rows]


@router.post("/barbers", response_model=BarberResponse, status_code=status.HTTP_201_CREATED)
def admin_create_barber(payload: AdminBarberCreateRequest, db: Session = Depends(get_db)) -> BarberResponse:
    barber = Barber(**payload.model_dump())
    db.add(barber)
    db.commit()
    db.refresh(barber)
    return BarberResponse.model_validate(barber)


@router.put("/barbers/{barber_id}", response_model=BarberResponse)
def admin_update_barber(
    barber_id: uuid.UUID,
    payload: AdminBarberUpdateRequest,
    db: Session = Depends(get_db),
) -> BarberResponse:
    barber = db.scalar(select(Barber).where(Barber.id == barber_id, Barber.deleted_at.is_(None)))
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(barber, field, value)
    db.commit()
    db.refresh(barber)
    return BarberResponse.model_validate(barber)


@router.post(
    "/barbers/{barber_id}/availability",
    response_model=BarberAvailabilityResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_add_barber_availability(
    barber_id: uuid.UUID,
    payload: AdminBarberAvailabilityRequest,
    db: Session = Depends(get_db),
) -> BarberAvailabilityResponse:
    barber = db.scalar(select(Barber).where(Barber.id == barber_id, Barber.deleted_at.is_(None)))
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")
    if (payload.day_of_week is None) == (payload.specific_date is None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either day_of_week (0-6) OR specific_date, not both.",
        )

    avail = BarberAvailability(barber_id=barber.id, **payload.model_dump())
    db.add(avail)
    db.commit()
    db.refresh(avail)
    return BarberAvailabilityResponse.model_validate(avail)
