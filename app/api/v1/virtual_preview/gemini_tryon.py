"""Gemini-powered virtual hairstyle try-on from an uploaded photo and a reference hairstyle image."""

import base64

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.services.gemini_service import gemini_tryon_service
from app.utils.image_utils import validate_image_upload

router = APIRouter()


@router.post("/gemini-tryon")
def gemini_virtual_tryon(
    person_image: UploadFile = File(...),
    hairstyle_image: UploadFile = File(...),
) -> dict[str, str]:
    """Blend the reference hairstyle (Image 2) naturally onto the uploaded person's photo (Image 1)."""
    person_bytes = person_image.file.read()
    hairstyle_bytes = hairstyle_image.file.read()
    validate_image_upload(person_bytes, person_image.content_type)
    validate_image_upload(hairstyle_bytes, hairstyle_image.content_type)

    try:
        preview_bytes, mime_type = gemini_tryon_service.generate_tryon(
            person_image_bytes=person_bytes,
            person_mime_type=person_image.content_type or "image/jpeg",
            hairstyle_image_bytes=hairstyle_bytes,
            hairstyle_mime_type=hairstyle_image.content_type or "image/jpeg",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Gemini virtual try-on failed: {exc}",
        ) from exc

    validate_image_upload(preview_bytes, mime_type if mime_type in {"image/jpeg", "image/png", "image/webp"} else "image/jpeg")

    return {
        "image_data_url": f"data:{mime_type};base64,{base64.b64encode(preview_bytes).decode('ascii')}",
        "mime_type": mime_type,
        "model": get_settings().GEMINI_MODEL,
    }
