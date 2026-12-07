"""Razorpay gateway client initialization and configuration helpers."""

from __future__ import annotations

import razorpay
from fastapi import HTTPException, status

from app.core.config import get_settings


def get_razorpay_client() -> tuple[razorpay.Client, str, str]:
    """Instantiate an authenticated Razorpay client or fail explicitly when unconfigured."""
    settings = get_settings()
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Razorpay API credentials are not configured on the server.",
        )
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    return client, settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET
