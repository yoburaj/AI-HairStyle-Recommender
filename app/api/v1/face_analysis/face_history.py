"""List customer face analysis history."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.face_analysis import FaceAnalysis
from app.models.user import User
from app.schema.face_analysis import FaceAnalysisResponse
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/history", response_model=list[FaceAnalysisResponse])
def list_my_face_analyses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FaceAnalysisResponse]:
    rows = list(
        db.scalars(
            select(FaceAnalysis)
            .where(FaceAnalysis.user_id == current_user.id, FaceAnalysis.deleted_at.is_(None))
            .order_by(FaceAnalysis.created_at.desc())
        ).all()
    )
    for row in rows:
        row.image_url = storage_service.get_access_url(row.image_s3_key)
    return [FaceAnalysisResponse.model_validate(r) for r in rows]
