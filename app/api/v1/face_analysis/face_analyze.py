"""Upload photo, verify consent, and run OpenCV + MediaPipe face analysis."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.face_analysis import FaceAnalysis
from app.models.user import User
from app.schema.face_analysis import FaceAnalysisResponse
from app.utils.AI_model import ai_face_analyzer, recommendation_engine
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/analyze", response_model=FaceAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_face_photo(
    file: UploadFile = File(...),
    consent_given: bool = Form(...),
    declared_hair_type: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FaceAnalysisResponse:
    if not consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Explicit customer consent is required before analyzing facial images.",
        )

    image_bytes = await file.read()
    ai_result = ai_face_analyzer.analyze_image(
        image_bytes=image_bytes,
        declared_hair_type=declared_hair_type or current_user.preferred_hair_type,
    )

    s3_key, image_url = storage_service.upload_bytes(
        content=image_bytes,
        folder=f"face-scans/{current_user.id}",
        content_type=file.content_type or "image/jpeg",
    )

    record = FaceAnalysis(
        user_id=current_user.id,
        image_s3_key=s3_key,
        image_url=image_url,
        detected_face_shape=ai_result.detected_face_shape,
        confidence_score=Decimal(f"{ai_result.confidence_score:.4f}"),
        facial_proportions=ai_result.facial_proportions,
        hair_characteristics=ai_result.hair_characteristics,
        analysis_metadata=ai_result.analysis_metadata,
        consent_given=True,
        consent_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.flush()

    recommendation_engine.generate_for_analysis(db=db, face_analysis=record, top_k=6)

    db.commit()
    db.refresh(record)
    record.image_url = storage_service.get_access_url(record.image_s3_key)
    return FaceAnalysisResponse.model_validate(record)
