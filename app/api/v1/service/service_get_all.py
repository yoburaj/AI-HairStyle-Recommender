"""List active grooming services."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.service import Service
from app.schema.service import ServiceResponse

router = APIRouter()


@router.get("", response_model=list[ServiceResponse])
def list_active_services(db: Session = Depends(get_db)) -> list[ServiceResponse]:
    rows = list(
        db.scalars(
            select(Service)
            .where(Service.is_active.is_(True), Service.deleted_at.is_(None))
            .order_by(Service.display_order.asc(), Service.name.asc())
        ).all()
    )
    return [ServiceResponse.model_validate(r) for r in rows]
