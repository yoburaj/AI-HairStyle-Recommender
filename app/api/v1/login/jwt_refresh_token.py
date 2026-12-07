"""JWT refresh token endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.login import AuthTokenResponse, RefreshTokenRequest
from app.schema.profile import UserProfileResponse
from app.utils.jwt_token import create_access_token, create_refresh_token, decode_jwt_token

router = APIRouter()


@router.post("/refresh", response_model=AuthTokenResponse)
def refresh_access_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    decoded = decode_jwt_token(payload.refresh_token, expected_type="refresh")
    user = db.scalar(
        select(User).where(User.id == decoded["sub"], User.deleted_at.is_(None), User.is_active.is_(True))
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account unavailable.")

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.role.value),
        user=UserProfileResponse.model_validate(user),
    )
