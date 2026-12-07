"""Module 5 route aggregator: Grooming Services."""

from fastapi import APIRouter

from app.api.v1.service.service_get_all import router as list_router
from app.api.v1.service.service_quote import router as quote_router

router = APIRouter(tags=["Module 5: Grooming Services"])
router.include_router(list_router, prefix="/services")
router.include_router(quote_router, prefix="/services")
