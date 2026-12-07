"""List saved virtual hairstyle previews."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.models.virtual_preview import VirtualPreview
from app.schema.virtual_preview import VirtualPreviewResponse
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("", response_model=list[VirtualPreviewResponse])
def list_saved_previews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[VirtualPreviewResponse]:
    rows = list(
        db.scalars(
            select(VirtualPreview)
            .where(
                VirtualPreview.user_id == current_user.id,
                VirtualPreview.is_saved.is_(True),
                VirtualPreview.deleted_at.is_(None),
            )
            .order_by(VirtualPreview.created_at.desc())
        ).all()
    )
    for row in rows:
        row.original_image_url = storage_service.get_access_url(row.original_image_s3_key)
        row.preview_image_url = storage_service.get_access_url(row.preview_image_s3_key)
    return [VirtualPreviewResponse.model_validate(r) for r in rows]
