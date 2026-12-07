"""Signup & logout endpoints."""

from app.api.v1.signup.logout import router as logout_router
from app.api.v1.signup.signup import router as signup_router

__all__ = ["logout_router", "signup_router"]
