"""Module 10 route aggregator: Admin Dashboard."""

from fastapi import APIRouter, Depends

from app.api.v1.admin.admin_appointments import router as appointments_router
from app.api.v1.admin.admin_barbers import router as barbers_router
from app.api.v1.admin.admin_hairstyles import router as hairstyles_router
from app.api.v1.admin.admin_payments import router as payments_router
from app.api.v1.admin.admin_reports import router as reports_router
from app.api.v1.admin.admin_services import router as services_router
from app.api.v1.admin.admin_users import router as users_router
from app.utils.jwt_token import require_admin

router = APIRouter(
    prefix="/admin",
    tags=["Module 10: Admin Dashboard"],
    dependencies=[Depends(require_admin)],
)
router.include_router(reports_router)
router.include_router(users_router)
router.include_router(services_router)
router.include_router(barbers_router)
router.include_router(hairstyles_router)
router.include_router(appointments_router)
router.include_router(payments_router)
