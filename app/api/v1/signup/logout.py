"""Customer logout endpoint."""

from fastapi import APIRouter, Depends

from app.models.user import User
from app.utils.jwt_token import get_current_user

router = APIRouter()


@router.post("/logout")
def logout_user(current_user: User = Depends(get_current_user)) -> dict[str, str]:
    """Acknowledge client-side JWT discard for the authenticated session."""
    return {"message": f"Logged out {current_user.email} successfully."}
