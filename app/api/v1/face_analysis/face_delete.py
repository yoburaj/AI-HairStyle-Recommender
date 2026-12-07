"""Soft-delete face analysis record and remove uploaded image from S3/storage."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.face_analysis import FaceAnalysis
from app.models.user import User
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.delete("/{analysis_id}", status_code=status.HTTP_200_OK)
def delete_face_analysis(
    analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    row = db.scalar(
        select(FaceAnalysis).where(
            FaceAnalysis.id == analysis_id,
            FaceAnalysis.user_id == current_user.id,
            FaceAnalysis.deleted_at.is_(None),
        )
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face analysis record not found.")

    storage_service.delete_object(row.image_s3_key)
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Face analysis record and uploaded image deleted successfully."}
