"""Customer registration endpoint."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schema.login import AuthTokenResponse
from app.schema.profile import UserProfileResponse
from app.schema.signup import UserRegisterRequest
from app.utils.hashing import hash_password
from app.utils.jwt_token import create_access_token, create_refresh_token

router = APIRouter()


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register_customer(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    """Register a new customer account with email, mobile number, and password."""
    normalized_email = payload.email.lower().strip()
    normalized_phone = payload.phone.strip()

    existing = db.scalar(
        select(User).where(
            or_(User.email == normalized_email, User.phone == normalized_phone),
            User.deleted_at.is_(None),
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email or mobile number already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        phone=normalized_phone,
        password_hash=hash_password(payload.password),
        role=UserRole.CUSTOMER,
        gender=payload.gender,
        preferred_hair_type=payload.preferred_hair_type,
        is_active=True,
        last_login_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.role.value),
        user=UserProfileResponse.model_validate(user),
    )
