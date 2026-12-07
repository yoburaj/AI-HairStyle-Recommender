"""Admin payment & refund monitoring endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.payment import Payment
from app.models.refund import Refund
from app.schema.payment import PaymentResponse, RefundResponse

router = APIRouter()


@router.get("/payments", response_model=list[PaymentResponse])
def admin_list_payments(db: Session = Depends(get_db)) -> list[PaymentResponse]:
    rows = list(db.scalars(select(Payment).order_by(Payment.created_at.desc())).all())
    return [PaymentResponse.model_validate(p) for p in rows]


@router.get("/refunds", response_model=list[RefundResponse])
def admin_list_refunds(db: Session = Depends(get_db)) -> list[RefundResponse]:
    rows = list(db.scalars(select(Refund).order_by(Refund.created_at.desc())).all())
    return [RefundResponse.model_validate(r) for r in rows]
