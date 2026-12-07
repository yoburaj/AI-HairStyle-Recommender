"""Middleware that logs 4xx client errors for API audit and security monitoring."""

from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("barbershop.client_errors")


class ClientErrorLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        if 400 <= response.status_code < 500:
            logger.warning(
                "CLIENT_ERROR method=%s path=%s status=%s client=%s",
                request.method,
                request.url.path,
                response.status_code,
                request.client.host if request.client else "unknown",
            )
        return response
