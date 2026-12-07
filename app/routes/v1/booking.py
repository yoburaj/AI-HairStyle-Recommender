"""Module 7 route aggregator: Appointment Booking."""

from fastapi import APIRouter

from app.api.v1.booking.booking_cancel import router as cancel_router
from app.api.v1.booking.booking_create import router as create_router
from app.api.v1.booking.booking_get_id import router as detail_router
from app.api.v1.booking.booking_get_my import router as my_router
from app.api.v1.booking.booking_reschedule import router as reschedule_router

router = APIRouter(tags=["Module 7: Appointment Bookings"])
router.include_router(create_router, prefix="/bookings")
router.include_router(my_router, prefix="/bookings")
router.include_router(detail_router, prefix="/bookings")
router.include_router(reschedule_router, prefix="/bookings")
router.include_router(cancel_router, prefix="/bookings")
