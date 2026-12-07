"""Generate landmark-aligned virtual hairstyle preview."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.face_analysis import FaceAnalysis
from app.models.hairstyle import Hairstyle
from app.models.user import User
from app.models.virtual_preview import VirtualPreview
from app.schema.virtual_preview import VirtualPreviewCreateRequest, VirtualPreviewResponse
from app.utils.AI_model import virtual_preview_service
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/generate", response_model=VirtualPreviewResponse, status_code=status.HTTP_201_CREATED)
def generate_virtual_preview(
    payload: VirtualPreviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VirtualPreviewResponse:
    analysis = db.scalar(
        select(FaceAnalysis).where(
            FaceAnalysis.id == payload.face_analysis_id,
            FaceAnalysis.user_id == current_user.id,
            FaceAnalysis.deleted_at.is_(None),
        )
    )
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face analysis not found.")

    hairstyle = db.scalar(
        select(Hairstyle).where(
            Hairstyle.id == payload.hairstyle_id,
            Hairstyle.is_active.is_(True),
            Hairstyle.deleted_at.is_(None),
        )
    )
    if not hairstyle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hairstyle not found.")

    original_bytes = storage_service.read_bytes(analysis.image_s3_key)
    preview_bytes, meta = virtual_preview_service.generate_preview(
        original_image_bytes=original_bytes,
        hairstyle=hairstyle,
    )

    preview_key, preview_url = storage_service.upload_bytes(
        content=preview_bytes,
        folder=f"virtual-previews/{current_user.id}",
        content_type="image/jpeg",
    )

    preview = VirtualPreview(
        user_id=current_user.id,
        face_analysis_id=analysis.id,
        hairstyle_id=hairstyle.id,
        original_image_s3_key=analysis.image_s3_key,
        original_image_url=storage_service.get_access_url(analysis.image_s3_key),
        preview_image_s3_key=preview_key,
        preview_image_url=preview_url,
        preview_metadata=meta,
        is_saved=payload.save_preview,
    )
    db.add(preview)
    db.commit()
    db.refresh(preview)
    preview.original_image_url = storage_service.get_access_url(preview.original_image_s3_key)
    preview.preview_image_url = storage_service.get_access_url(preview.preview_image_s3_key)
    return VirtualPreviewResponse.model_validate(preview)
