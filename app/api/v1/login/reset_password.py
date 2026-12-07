"""Password reset verification & update endpoint."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.login import ResetPasswordRequest
from app.utils.hashing import hash_password, hash_reset_token

router = APIRouter()


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    token_digest = hash_reset_token(payload.token)
    now = datetime.now(timezone.utc)
    user = db.scalar(
        select(User).where(
            User.password_reset_token_hash == token_digest,
            User.password_reset_expires_at > now,
            User.deleted_at.is_(None),
        )
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    user.password_hash = hash_password(payload.new_password)
    user.password_reset_token_hash = None
    user.password_reset_expires_at = None
    db.commit()
    return {"message": "Password has been reset successfully."}
