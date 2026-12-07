"""Delete a saved virtual hairstyle preview."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.models.virtual_preview import VirtualPreview
from app.utils.file_utils import storage_service
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.delete("/{preview_id}", status_code=status.HTTP_200_OK)
def delete_virtual_preview(
    preview_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    row = db.scalar(
        select(VirtualPreview).where(
            VirtualPreview.id == preview_id,
            VirtualPreview.user_id == current_user.id,
            VirtualPreview.deleted_at.is_(None),
        )
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Virtual preview not found.")

    storage_service.delete_object(row.preview_image_s3_key)
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Virtual preview deleted successfully."}
