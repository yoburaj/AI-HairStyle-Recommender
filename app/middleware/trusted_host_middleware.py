"""Trusted host middleware configuration."""

from fastapi import FastAPI
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import get_settings


def add_trusted_host_middleware(app: FastAPI) -> None:
    settings = get_settings()
    hosts = settings.allowed_host_list
    if hosts and hosts != ["*"]:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts)
