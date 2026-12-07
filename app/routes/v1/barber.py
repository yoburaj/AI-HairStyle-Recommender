"""Module 6 route aggregator: Barbers & Availability."""

from fastapi import APIRouter

from app.api.v1.barber.barber_get_all import router as list_router
from app.api.v1.barber.barber_get_id import router as detail_router
from app.api.v1.barber.barber_schedule import router as schedule_router
from app.api.v1.barber.barber_slots import router as slots_router

router = APIRouter(tags=["Module 6: Barbers & Availability"])
router.include_router(list_router, prefix="/barbers")
router.include_router(detail_router, prefix="/barbers")
router.include_router(schedule_router, prefix="/barbers")
router.include_router(slots_router, prefix="/barbers")
