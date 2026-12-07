"""Admin user management endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.schema.admin import AdminUserUpdateRequest
from app.schema.profile import UserProfileResponse

router = APIRouter()


@router.get("/users", response_model=list[UserProfileResponse])
def admin_list_users(db: Session = Depends(get_db)) -> list[UserProfileResponse]:
    rows = list(
        db.scalars(select(User).where(User.deleted_at.is_(None)).order_by(User.created_at.desc())).all()
    )
    return [UserProfileResponse.model_validate(u) for u in rows]


@router.patch("/users/{user_id}", response_model=UserProfileResponse)
def admin_update_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdateRequest,
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    user = db.scalar(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.role is not None:
        user.role = payload.role
    db.commit()
    db.refresh(user)
    return UserProfileResponse.model_validate(user)
