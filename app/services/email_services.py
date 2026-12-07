"""Email dispatch service for booking confirmations and password reset notices."""

from __future__ import annotations

import logging

logger = logging.getLogger("barbershop.email")


def send_transactional_email(*, to_email: str, subject: str, body: str) -> None:
    """Log/dispatch transactional email hook (integrate SMTP/SES credentials in production)."""
    logger.info("EMAIL_DISPATCH to=%s subject=%s", to_email, subject)
