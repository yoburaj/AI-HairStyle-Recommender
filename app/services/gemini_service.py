"""Gemini image-editing service for natural virtual hairstyle try-on."""

from __future__ import annotations

import base64

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings

GEMINI_TRYON_PROMPT = (
    "Replace only the hair of the person in Image 1 with the hairstyle, texture, and color "
    "from Image 2. Re-project the hair naturally onto Image 1's 3D head angle, scalp hairline, "
    "and ambient lighting, blending stray strands into the background. Keep the face, skin pores, "
    "expression, pose, clothing, framing, and background of Image 1 identical."
)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"


class GeminiTryOnService:
    """Generates a virtual try-on image from a person photo (Image 1) and a hairstyle reference (Image 2)."""

    def generate_tryon(
        self,
        person_image_bytes: bytes,
        person_mime_type: str,
        hairstyle_image_bytes: bytes,
        hairstyle_mime_type: str,
    ) -> tuple[bytes, str]:
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="GEMINI_API_KEY is not configured. Set it in the backend .env file.",
            )

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": GEMINI_TRYON_PROMPT},
                        {
                            "inline_data": {
                                "mime_type": person_mime_type,
                                "data": base64.b64encode(person_image_bytes).decode("ascii"),
                            }
                        },
                        {
                            "inline_data": {
                                "mime_type": hairstyle_mime_type,
                                "data": base64.b64encode(hairstyle_image_bytes).decode("ascii"),
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {"responseModalities": ["IMAGE"]},
        }

        try:
            response = httpx.post(
                f"{GEMINI_API_BASE}/models/{settings.GEMINI_MODEL}:generateContent",
                headers={"x-goog-api-key": settings.GEMINI_API_KEY, "Content-Type": "application/json"},
                json=payload,
                timeout=180.0,
            )
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini try-on request failed: {exc}",
            ) from exc

        if response.status_code != 200:
            upstream = response.text[:400].replace(settings.GEMINI_API_KEY, "***")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini try-on failed ({response.status_code}): {upstream}",
            )

        data = response.json()
        prompt_feedback = data.get("promptFeedback") or {}
        if prompt_feedback.get("blockReason"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Gemini blocked the try-on request: {prompt_feedback['blockReason']}. "
                "Please use a clear front-facing portrait photo.",
            )

        for candidate in data.get("candidates") or []:
            for part in (candidate.get("content") or {}).get("parts") or []:
                inline_data = part.get("inlineData") or part.get("inline_data") or {}
                encoded = inline_data.get("data")
                if encoded:
                    mime_type = inline_data.get("mimeType") or inline_data.get("mime_type") or "image/jpeg"
                    return base64.b64decode(encoded), mime_type

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini returned no image for the virtual try-on. Please try another photo or hairstyle.",
        )


gemini_tryon_service = GeminiTryOnService()
