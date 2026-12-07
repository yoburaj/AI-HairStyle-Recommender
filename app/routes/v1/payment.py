"""Module 8 route aggregator: Razorpay Payments & Refunds."""

from fastapi import APIRouter

from app.api.v1.payment.payment import router as payment_router
from app.api.v1.payment.transactions import router as transactions_router

router = APIRouter(prefix="/payments", tags=["Module 8: Razorpay Payments & Refunds"])
router.include_router(payment_router)
router.include_router(transactions_router)
