"""Admin hairstyle catalogue & AI recommendation tuning endpoints."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models.ai_recommendation import AIRecommendation
from app.models.hairstyle import Hairstyle
from app.schema.admin import (
    AdminHairstyleCreateRequest,
    AdminHairstyleUpdateRequest,
    AdminRecommendationUpdateRequest,
)
from app.schema.hairstyle import HairstyleResponse
from app.schema.recommendation import AIRecommendationResponse

router = APIRouter()


@router.get("/hairstyles", response_model=list[HairstyleResponse])
def admin_list_hairstyles(db: Session = Depends(get_db)) -> list[HairstyleResponse]:
    rows = list(
        db.scalars(
            select(Hairstyle).where(Hairstyle.deleted_at.is_(None)).order_by(Hairstyle.name.asc())
        ).all()
    )
    return [HairstyleResponse.model_validate(h) for h in rows]


@router.post("/hairstyles", response_model=HairstyleResponse, status_code=status.HTTP_201_CREATED)
def admin_create_hairstyle(
    payload: AdminHairstyleCreateRequest,
    db: Session = Depends(get_db),
) -> HairstyleResponse:
    style = Hairstyle(**payload.model_dump())
    db.add(style)
    db.commit()
    db.refresh(style)
    return HairstyleResponse.model_validate(style)


@router.put("/hairstyles/{hairstyle_id}", response_model=HairstyleResponse)
def admin_update_hairstyle(
    hairstyle_id: uuid.UUID,
    payload: AdminHairstyleUpdateRequest,
    db: Session = Depends(get_db),
) -> HairstyleResponse:
    style = db.scalar(
        select(Hairstyle).where(Hairstyle.id == hairstyle_id, Hairstyle.deleted_at.is_(None))
    )
    if not style:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hairstyle not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(style, field, value)
    db.commit()
    db.refresh(style)
    return HairstyleResponse.model_validate(style)


@router.delete("/hairstyles/{hairstyle_id}")
def admin_delete_hairstyle(hairstyle_id: uuid.UUID, db: Session = Depends(get_db)) -> dict[str, str]:
    style = db.scalar(
        select(Hairstyle).where(Hairstyle.id == hairstyle_id, Hairstyle.deleted_at.is_(None))
    )
    if not style:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hairstyle not found.")
    style.is_active = False
    style.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Hairstyle archived."}


@router.get("/ai-recommendations", response_model=list[AIRecommendationResponse])
def admin_list_ai_recommendations(db: Session = Depends(get_db)) -> list[AIRecommendationResponse]:
    rows = list(
        db.scalars(
            select(AIRecommendation)
            .options(joinedload(AIRecommendation.hairstyle))
            .order_by(AIRecommendation.created_at.desc())
            .limit(100)
        ).all()
    )
    return [AIRecommendationResponse.model_validate(r) for r in rows]


@router.patch("/ai-recommendations/{recommendation_id}", response_model=AIRecommendationResponse)
def admin_update_ai_recommendation(
    recommendation_id: uuid.UUID,
    payload: AdminRecommendationUpdateRequest,
    db: Session = Depends(get_db),
) -> AIRecommendationResponse:
    rec = db.scalar(
        select(AIRecommendation)
        .options(joinedload(AIRecommendation.hairstyle))
        .where(AIRecommendation.id == recommendation_id)
    )
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recommendation not found.")
    if payload.match_score is not None:
        rec.match_score = payload.match_score
    if payload.explanation is not None:
        rec.explanation = payload.explanation
    db.commit()
    db.refresh(rec)
    return AIRecommendationResponse.model_validate(rec)
