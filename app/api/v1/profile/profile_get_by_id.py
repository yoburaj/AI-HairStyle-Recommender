"""Get current authenticated user's profile."""

from fastapi import APIRouter, Depends

from app.models.user import User
from app.schema.profile import UserProfileResponse
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.get("/me", response_model=UserProfileResponse)
def get_my_profile(current_user: User = Depends(get_current_user)) -> UserProfileResponse:
    return UserProfileResponse.model_validate(current_user)
