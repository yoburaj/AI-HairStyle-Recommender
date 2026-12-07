"""Retrieve ranked AI recommendations for a face analysis scan."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.ai_recommendation import AIRecommendation
from app.models.face_analysis import FaceAnalysis
from app.models.user import User
from app.schema.recommendation import AIRecommendationResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/{face_analysis_id}", response_model=list[AIRecommendationResponse])
def get_recommendations_for_analysis(
    face_analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AIRecommendationResponse]:
    analysis = db.scalar(
        select(FaceAnalysis).where(
            FaceAnalysis.id == face_analysis_id,
            FaceAnalysis.user_id == current_user.id,
            FaceAnalysis.deleted_at.is_(None),
        )
    )
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face analysis not found.")

    recs = list(
        db.scalars(
            select(AIRecommendation)
            .options(joinedload(AIRecommendation.hairstyle))
            .where(AIRecommendation.face_analysis_id == face_analysis_id)
            .order_by(AIRecommendation.rank_order.asc())
        ).all()
    )
    return [AIRecommendationResponse.model_validate(r) for r in recs]
