"""Middleware registration package."""

from fastapi import FastAPI

from app.middleware.auth_middleware import AuthContextMiddleware
from app.middleware.client_error_logging_middleware import ClientErrorLoggingMiddleware
from app.middleware.cors_middleware import add_cors_middleware
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.middleware.rate_limit_middleware import RateLimitMiddleware
from app.middleware.trusted_host_middleware import add_trusted_host_middleware


def register_middlewares(app: FastAPI) -> None:
    """Attach security, CORS, rate-limiting, and observability middlewares in safe order."""
    add_trusted_host_middleware(app)
    add_cors_middleware(app)
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(ClientErrorLoggingMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(AuthContextMiddleware)
