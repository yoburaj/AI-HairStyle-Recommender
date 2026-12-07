"""Admin configurable service & INR pricing management endpoints."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.service import Service
from app.schema.admin import AdminServiceCreateRequest, AdminServiceUpdateRequest
from app.schema.service import ServiceResponse

router = APIRouter()


@router.get("/services", response_model=list[ServiceResponse])
def admin_list_all_services(db: Session = Depends(get_db)) -> list[ServiceResponse]:
    rows = list(
        db.scalars(
            select(Service)
            .where(Service.deleted_at.is_(None))
            .order_by(Service.display_order.asc(), Service.name.asc())
        ).all()
    )
    return [ServiceResponse.model_validate(s) for s in rows]


@router.post("/services", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def admin_create_service(payload: AdminServiceCreateRequest, db: Session = Depends(get_db)) -> ServiceResponse:
    exists = db.scalar(select(Service).where(Service.name == payload.name.strip()))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Service name already exists.")
    service = Service(**payload.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return ServiceResponse.model_validate(service)


@router.put("/services/{service_id}", response_model=ServiceResponse)
def admin_update_service(
    service_id: uuid.UUID,
    payload: AdminServiceUpdateRequest,
    db: Session = Depends(get_db),
) -> ServiceResponse:
    service = db.scalar(select(Service).where(Service.id == service_id, Service.deleted_at.is_(None)))
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return ServiceResponse.model_validate(service)


@router.delete("/services/{service_id}")
def admin_soft_delete_service(service_id: uuid.UUID, db: Session = Depends(get_db)) -> dict[str, str]:
    service = db.scalar(select(Service).where(Service.id == service_id, Service.deleted_at.is_(None)))
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")
    service.is_active = False
    service.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Service deactivated and archived."}
