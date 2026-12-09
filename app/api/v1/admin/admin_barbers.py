"""Admin individual barber & schedule management endpoints."""

import datetime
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
from app.schema.barber import AdminBarberResponse, BarberAvailabilityResponse

router = APIRouter()


def _clean_optional_str(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _clean_specializations(items: list[str] | None) -> list[str]:
    if not items:
        return []
    return [item.strip() for item in items if item and item.strip()]


def _ensure_unique_contact(
    db: Session,
    *,
    email: str | None,
    phone: str | None,
    exclude_barber_id: uuid.UUID | None = None,
) -> None:
    if email is not None:
        stmt = select(Barber).where(Barber.email == email)
        if exclude_barber_id is not None:
            stmt = stmt.where(Barber.id != exclude_barber_id)
        if db.scalar(stmt):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A barber with this email already exists.",
            )
    if phone is not None:
        stmt = select(Barber).where(Barber.phone == phone)
        if exclude_barber_id is not None:
            stmt = stmt.where(Barber.id != exclude_barber_id)
        if db.scalar(stmt):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A barber with this phone number already exists.",
            )


def _create_default_availability(db: Session, barber_id: uuid.UUID) -> None:
    """Seed standard Tue-Sun shop hours (Monday off) so new barbers can be booked right away."""
    for dow in range(7):
        if dow == 1:
            db.add(
                BarberAvailability(
                    barber_id=barber_id,
                    day_of_week=dow,
                    start_time=None,
                    end_time=None,
                    is_available=False,
                    notes="Weekly off - Monday",
                )
            )
        else:
            db.add(
                BarberAvailability(
                    barber_id=barber_id,
                    day_of_week=dow,
                    start_time=datetime.time(10, 0),
                    end_time=datetime.time(20, 0),
                    is_available=True,
                    notes="Regular shift",
                )
            )


@router.get("/barbers", response_model=list[AdminBarberResponse])
def admin_list_barbers(db: Session = Depends(get_db)) -> list[AdminBarberResponse]:
    rows = list(
        db.scalars(
            select(Barber).where(Barber.deleted_at.is_(None)).order_by(Barber.full_name.asc())
        ).all()
    )
    return [AdminBarberResponse.model_validate(b) for b in rows]


def _normalize_barber_payload(data: dict) -> dict:
    """Trim strings, lowercase email, and drop blank specialization entries."""
    normalized = dict(data)
    if "full_name" in normalized and normalized["full_name"] is not None:
        normalized["full_name"] = normalized["full_name"].strip()
    if "email" in normalized:
        normalized["email"] = _clean_optional_str(normalized["email"])
        if normalized["email"]:
            normalized["email"] = normalized["email"].lower()
    if "phone" in normalized and normalized["phone"] is not None:
        normalized["phone"] = normalized["phone"].strip()
    if "bio" in normalized:
        normalized["bio"] = _clean_optional_str(normalized["bio"])
    if "profile_image_url" in normalized:
        normalized["profile_image_url"] = _clean_optional_str(normalized["profile_image_url"])
    if "specializations" in normalized:
        normalized["specializations"] = _clean_specializations(normalized["specializations"])
    return normalized


@router.post("/barbers", response_model=AdminBarberResponse, status_code=status.HTTP_201_CREATED)
def admin_create_barber(
    payload: AdminBarberCreateRequest,
    db: Session = Depends(get_db),
) -> AdminBarberResponse:
    data = _normalize_barber_payload(payload.model_dump())
    _ensure_unique_contact(db, email=data.get("email"), phone=data.get("phone"))

    barber = Barber(**data)
    db.add(barber)
    db.flush()
    _create_default_availability(db, barber.id)
    db.commit()
    db.refresh(barber)
    return AdminBarberResponse.model_validate(barber)


@router.put("/barbers/{barber_id}", response_model=AdminBarberResponse)
def admin_update_barber(
    barber_id: uuid.UUID,
    payload: AdminBarberUpdateRequest,
    db: Session = Depends(get_db),
) -> AdminBarberResponse:
    barber = db.scalar(select(Barber).where(Barber.id == barber_id, Barber.deleted_at.is_(None)))
    if not barber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Barber not found.")

    updates = _normalize_barber_payload(payload.model_dump(exclude_unset=True))
    _ensure_unique_contact(
        db,
        email=updates.get("email"),
        phone=updates.get("phone"),
        exclude_barber_id=barber.id,
    )

    for field, value in updates.items():
        setattr(barber, field, value)
    db.commit()
    db.refresh(barber)
    return AdminBarberResponse.model_validate(barber)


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
