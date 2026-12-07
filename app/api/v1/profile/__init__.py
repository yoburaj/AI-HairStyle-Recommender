"""Customer profile endpoints."""

from app.api.v1.profile.profile_get_by_id import router as profile_get_router
from app.api.v1.profile.profile_update import router as profile_update_router

__all__ = ["profile_get_router", "profile_update_router"]
