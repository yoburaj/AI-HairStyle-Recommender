"""Module 2 route aggregator: AI Face Analysis."""

from fastapi import APIRouter

from app.api.v1.face_analysis.face_analyze import router as analyze_router
from app.api.v1.face_analysis.face_delete import router as delete_router
from app.api.v1.face_analysis.face_get_id import router as get_id_router
from app.api.v1.face_analysis.face_history import router as history_router

router = APIRouter(prefix="/face-analysis", tags=["Module 2: AI Face Analysis"])
router.include_router(analyze_router)
router.include_router(history_router)
router.include_router(get_id_router)
router.include_router(delete_router)
