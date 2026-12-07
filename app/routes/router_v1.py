from fastapi import APIRouter

from app.routes.v1 import (
    admin,
    auth,
    barber,
    booking,
    face_analysis,
    hairstyle,
    payment,
    recommendation,
    review,
    service,
    virtual_preview,
)

router_v1 = APIRouter()
router_v1.include_router(auth.router)
router_v1.include_router(face_analysis.router)
router_v1.include_router(hairstyle.router)
router_v1.include_router(recommendation.router)
router_v1.include_router(virtual_preview.router)
router_v1.include_router(service.router)
router_v1.include_router(barber.router)
router_v1.include_router(booking.router)
router_v1.include_router(payment.router)
router_v1.include_router(review.router)
router_v1.include_router(admin.router)
