"""Login endpoint (email or mobile number)."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.login import AuthTokenResponse, UserLoginRequest
from app.schema.profile import UserProfileResponse
from app.utils.hashing import verify_password
from app.utils.jwt_token import create_access_token, create_refresh_token

router = APIRouter()


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    """Authenticate customer or admin using email or mobile number."""
    identifier = payload.identifier.strip()
    user = db.scalar(
        select(User).where(
            or_(User.email == identifier.lower(), User.phone == identifier),
            User.deleted_at.is_(None),
        )
    )
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/mobile number or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is deactivated. Please contact support.",
        )

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.role.value),
        user=UserProfileResponse.model_validate(user),
    )
