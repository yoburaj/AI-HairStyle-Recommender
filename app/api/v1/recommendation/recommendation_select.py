"""Mark a recommended hairstyle as customer's preferred choice."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.ai_recommendation import AIRecommendation
from app.models.user import User
from app.schema.recommendation import AIRecommendationResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/{recommendation_id}/select", response_model=AIRecommendationResponse)
def select_recommended_hairstyle(
    recommendation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AIRecommendationResponse:
    rec = db.scalar(
        select(AIRecommendation)
        .options(joinedload(AIRecommendation.hairstyle))
        .where(
            AIRecommendation.id == recommendation_id,
            AIRecommendation.user_id == current_user.id,
        )
    )
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recommendation not found.")

    siblings = db.scalars(
        select(AIRecommendation).where(AIRecommendation.face_analysis_id == rec.face_analysis_id)
    ).all()
    for sib in siblings:
        sib.is_selected = sib.id == rec.id

    db.commit()
    db.refresh(rec)
    return AIRecommendationResponse.model_validate(rec)
