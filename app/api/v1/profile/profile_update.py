"""Update current authenticated user's profile."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.profile import ProfileUpdateRequest, UserProfileResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.put("/me", response_model=UserProfileResponse)
def update_my_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    if payload.phone is not None:
        cleaned_phone = payload.phone.strip()
        duplicate = db.scalar(
            select(User).where(
                User.phone == cleaned_phone,
                User.id != current_user.id,
                User.deleted_at.is_(None),
            )
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This mobile number is already registered to another account.",
            )
        current_user.phone = cleaned_phone

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.gender is not None:
        current_user.gender = payload.gender
    if payload.preferred_hair_type is not None:
        current_user.preferred_hair_type = payload.preferred_hair_type

    db.commit()
    db.refresh(current_user)
    return UserProfileResponse.model_validate(current_user)
