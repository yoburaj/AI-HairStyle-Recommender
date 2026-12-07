"""Pydantic schemas for login, token refresh & password reset."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field

from app.schema.profile import UserProfileResponse


class UserLoginRequest(BaseModel):
    identifier: str = Field(min_length=3, description="Registered email or mobile number")
    password: str = Field(min_length=1, max_length=128)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=10)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token: str | None = Field(
        default=None,
        description="Returned only in non-production environments for API testing.",
    )


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=16)
    new_password: str = Field(min_length=8, max_length=128)


class AuthTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserProfileResponse
