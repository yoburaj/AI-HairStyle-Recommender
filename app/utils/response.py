"""Standard response and validation helpers."""

from __future__ import annotations

from typing import Any


def message_response(message: str, **extra: Any) -> dict[str, Any]:
    return {"message": message, **extra}
