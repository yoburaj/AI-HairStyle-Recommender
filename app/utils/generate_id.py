"""Unique human-readable reference & receipt ID generators."""

from __future__ import annotations

import secrets
from datetime import datetime, timezone


def generate_booking_reference(date_yyyymmdd: str) -> str:
    return f"BK-{date_yyyymmdd}-{secrets.token_hex(3).upper()}"


def generate_receipt_number() -> str:
    return f"RCPT-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
