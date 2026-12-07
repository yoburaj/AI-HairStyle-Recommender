"""List active barbers."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.barber import Barber
from app.schema.barber import BarberResponse

router = APIRouter()


@router.get("", response_model=list[BarberResponse])
def list_active_barbers(db: Session = Depends(get_db)) -> list[BarberResponse]:
    rows = list(
        db.scalars(
            select(Barber)
            .where(Barber.is_active.is_(True), Barber.deleted_at.is_(None))
            .order_by(Barber.average_rating.desc(), Barber.experience_years.desc())
        ).all()
    )
    return [BarberResponse.model_validate(r) for r in rows]
