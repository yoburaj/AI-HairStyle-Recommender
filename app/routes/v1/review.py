"""Module 9 route aggregator: Reviews & Ratings."""

from fastapi import APIRouter

from app.api.v1.review.review_create import router as create_router
from app.api.v1.review.review_get_barber import router as barber_reviews_router
from app.api.v1.review.review_get_my import router as my_reviews_router

router = APIRouter(tags=["Module 9: Reviews & Ratings"])
router.include_router(create_router, prefix="/reviews")
router.include_router(my_reviews_router, prefix="/reviews")
router.include_router(barber_reviews_router, prefix="/reviews")
