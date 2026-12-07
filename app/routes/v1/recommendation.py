"""Module 3 route aggregator: AI Recommendations & Favourites."""

from fastapi import APIRouter

from app.api.v1.recommendation.favorite_delete import router as fav_delete_router
from app.api.v1.recommendation.favorite_get_all import router as fav_list_router
from app.api.v1.recommendation.favorite_post import router as fav_post_router
from app.api.v1.recommendation.recommendation_get import router as rec_get_router
from app.api.v1.recommendation.recommendation_select import router as rec_select_router

router = APIRouter(prefix="/recommendations", tags=["Module 3: AI Recommendations & Favourites"])
router.include_router(fav_list_router)
router.include_router(fav_post_router)
router.include_router(fav_delete_router)
router.include_router(rec_get_router)
router.include_router(rec_select_router)
