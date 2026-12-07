"""Module 1 route aggregator: Authentication, Password Reset & Profile."""

from fastapi import APIRouter

from app.api.v1.login import (
    forgot_password_router,
    login_router,
    refresh_router,
    reset_password_router,
)
from app.api.v1.profile import profile_get_router, profile_update_router
from app.api.v1.signup import logout_router, signup_router

router = APIRouter(prefix="/auth", tags=["Module 1: Authentication & Profile"])
router.include_router(signup_router)
router.include_router(logout_router)
router.include_router(login_router)
router.include_router(refresh_router)
router.include_router(forgot_password_router)
router.include_router(reset_password_router)
router.include_router(profile_get_router)
router.include_router(profile_update_router)
