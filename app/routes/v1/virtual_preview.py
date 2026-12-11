"""Module 4 route aggregator: Virtual Hairstyle Preview."""

from fastapi import APIRouter

from app.api.v1.virtual_preview.gemini_tryon import router as gemini_tryon_router
from app.api.v1.virtual_preview.preview_delete import router as delete_router
from app.api.v1.virtual_preview.preview_generate import router as generate_router
from app.api.v1.virtual_preview.preview_get_all import router as list_router

router = APIRouter(tags=["Module 4: Virtual Hairstyle Preview"])
router.include_router(generate_router, prefix="/previews")
router.include_router(gemini_tryon_router, prefix="/previews")
router.include_router(list_router, prefix="/previews")
router.include_router(delete_router, prefix="/previews")
