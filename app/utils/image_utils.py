"""Image validation utilities."""

from __future__ import annotations

from fastapi import HTTPException, status

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def validate_image_upload(content: bytes, content_type: str | None) -> str:
    """Validate uploaded image MIME type and byte size, returning normalized extension."""
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Please upload JPEG, PNG, or WEBP.",
        )
    if not content or len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image size must be between 1 byte and 10 MB.",
        )
    return ALLOWED_IMAGE_TYPES[content_type]
