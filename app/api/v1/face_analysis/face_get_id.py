"""Retrieve single face analysis record."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.face_analysis import FaceAnalysis
from app.models.user import User
from app.schema.face_analysis import FaceAnalysisResponse
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/{analysis_id}", response_model=FaceAnalysisResponse)
def get_face_analysis(
    analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FaceAnalysisResponse:
    row = db.scalar(
        select(FaceAnalysis).where(
            FaceAnalysis.id == analysis_id,
            FaceAnalysis.user_id == current_user.id,
            FaceAnalysis.deleted_at.is_(None),
        )
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face analysis record not found.")
    row.image_url = storage_service.get_access_url(row.image_s3_key)
    return FaceAnalysisResponse.model_validate(row)
