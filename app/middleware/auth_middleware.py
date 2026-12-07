"""Lightweight JWT context extractor middleware (non-blocking for public routes)."""

from __future__ import annotations

import jwt
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.core.config import get_settings


class AuthContextMiddleware(BaseHTTPMiddleware):
    """Populates request.state.user_id and request.state.user_role when a valid Bearer token is present."""

    async def dispatch(self, request: Request, call_next):
        request.state.user_id = None
        request.state.user_role = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
            settings = get_settings()
            try:
                payload = jwt.decode(
                    token,
                    settings.JWT_SECRET_KEY,
                    algorithms=[settings.JWT_ALGORITHM],
                )
                if payload.get("type") == "access":
                    request.state.user_id = payload.get("sub")
                    request.state.user_role = payload.get("role")
            except jwt.PyJWTError:
                pass
        return await call_next(request)
