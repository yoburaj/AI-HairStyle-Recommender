"""Module 3 route aggregator: Hairstyle Catalogue."""

from fastapi import APIRouter

from app.api.v1.hairstyle.hairstyle_get_all import router as list_router
from app.api.v1.hairstyle.hairstyle_get_id import router as detail_router

router = APIRouter(tags=["Module 3: Hairstyle Catalogue"])
router.include_router(list_router, prefix="/hairstyles")
router.include_router(detail_router, prefix="/hairstyles")
