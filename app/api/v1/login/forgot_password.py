"""Forgot password token issuance endpoint."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.database import get_db
from app.models.user import User
from app.schema.login import ForgotPasswordRequest, ForgotPasswordResponse
from app.utils.hashing import generate_reset_token

router = APIRouter()


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)) -> ForgotPasswordResponse:
    settings = get_settings()
    user = db.scalar(
        select(User).where(User.email == payload.email.lower().strip(), User.deleted_at.is_(None))
    )
    raw_token: str | None = None
    if user and user.is_active:
        raw_token, token_digest = generate_reset_token()
        user.password_reset_token_hash = token_digest
        user.password_reset_expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
        )
        db.commit()

    return ForgotPasswordResponse(
        message="If an account matches that email, a password reset link has been issued.",
        reset_token=raw_token if settings.APP_ENV != "production" else None,
    )
