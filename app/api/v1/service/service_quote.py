"""Dynamic service price & duration calculator endpoint."""

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.service import Service
from app.schema.service import ServiceQuoteLineItem, ServiceQuoteRequest, ServiceQuoteResponse

router = APIRouter()


@router.post("/calculate-quote", response_model=ServiceQuoteResponse)
def calculate_services_quote(
    payload: ServiceQuoteRequest,
    db: Session = Depends(get_db),
) -> ServiceQuoteResponse:
    unique_ids = list(dict.fromkeys(payload.service_ids))
    rows = list(
        db.scalars(
            select(Service)
            .where(
                Service.id.in_(unique_ids),
                Service.is_active.is_(True),
                Service.deleted_at.is_(None),
            )
            .order_by(Service.display_order.asc(), Service.name.asc())
        ).all()
    )
    if len(rows) != len(unique_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more selected services are unavailable.",
        )

    items = [
        ServiceQuoteLineItem(
            service_id=s.id,
            name=s.name,
            unit_price=s.price,
            duration_minutes=s.duration_minutes,
            quantity=1,
            line_total=s.price,
        )
        for s in rows
    ]
    subtotal = sum((item.line_total for item in items), Decimal("0.00"))
    total_duration = sum(item.duration_minutes for item in items)

    return ServiceQuoteResponse(
        items=items,
        subtotal_amount=subtotal,
        total_duration_minutes=total_duration,
        currency="INR",
    )
