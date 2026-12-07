"""Domain validation helpers."""

from __future__ import annotations

import uuid

from fastapi import HTTPException, status


def parse_uuid(value: str, field_name: str = "id") -> uuid.UUID:
    try:
        return uuid.UUID(value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid UUID format for '{field_name}'.",
        ) from exc
