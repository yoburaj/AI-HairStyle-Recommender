"""OpenCV + MediaPipe AI face analyzer, hairstyle recommendation engine, and virtual preview renderer."""

from __future__ import annotations

import math
import urllib.request
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

import cv2
import mediapipe as mp
import numpy as np
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ai_recommendation import AIRecommendation
from app.models.enums import FaceShapeType
from app.models.face_analysis import FaceAnalysis
from app.models.hairstyle import Hairstyle


@dataclass
class FaceAnalysisResult:
    detected_face_shape: FaceShapeType
    confidence_score: float
    facial_proportions: dict[str, Any]
    hair_characteristics: dict[str, Any]
    analysis_metadata: dict[str, Any]
    anchor_landmarks: dict[str, tuple[int, int]]


FACE_LANDMARKER_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
FACE_LANDMARKER_PATH = (
    Path(__file__).resolve().parents[1] / "assets" / "models" / "face_landmarker.task"
)


def _ensure_landmarker_model() -> Path:
    if not FACE_LANDMARKER_PATH.exists():
        FACE_LANDMARKER_PATH.parent.mkdir(parents=True, exist_ok=True)
        try:
            urllib.request.urlretrieve(FACE_LANDMARKER_URL, str(FACE_LANDMARKER_PATH))
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"MediaPipe FaceLandmarker model file is missing and could not be downloaded: {exc}",
            ) from exc
    return FACE_LANDMARKER_PATH


def _detect_face_landmarks(rgb: np.ndarray, min_confidence: float = 0.55) -> list[Any]:
    """Detect facial landmarks using MediaPipe Tasks FaceLandmarker (1.x) or FaceMesh (0.10.x)."""
    try:
        from mediapipe.tasks.python.core.base_options import BaseOptions
        from mediapipe.tasks.python.vision import (
            FaceLandmarker,
            FaceLandmarkerOptions,
            RunningMode,
        )

        model_path = _ensure_landmarker_model()
        options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model_path)),
            running_mode=RunningMode.IMAGE,
            num_faces=1,
            min_face_detection_confidence=min_confidence,
            min_face_presence_confidence=min_confidence,
        )
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
        with FaceLandmarker.create_from_options(options) as landmarker:
            result = landmarker.detect(mp_image)
        if not result.face_landmarks:
            return []
        return list(result.face_landmarks[0])
    except ImportError:
        pass

    if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
        with mp.solutions.face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_confidence,
        ) as face_mesh:
            results = face_mesh.process(rgb)
        if not results.multi_face_landmarks:
            return []
        return list(results.multi_face_landmarks[0].landmark)

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="MediaPipe face landmark runtime is unavailable on the server.",
    )


def _euclidean(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def _angle_deg(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    norm_ba = math.hypot(*ba)
    norm_bc = math.hypot(*bc)
    if norm_ba == 0 or norm_bc == 0:
        return 120.0
    cos_theta = max(-1.0, min(1.0, (ba[0] * bc[0] + ba[1] * bc[1]) / (norm_ba * norm_bc)))
    return math.degrees(math.acos(cos_theta))


class AIFaceAnalyzer:
    """Analyses facial geometry and upper-crown hair characteristics using OpenCV + MediaPipe."""

    def analyze_image(
        self,
        image_bytes: bytes,
        declared_hair_type: str | None = None,
    ) -> FaceAnalysisResult:
        np_arr = np.frombuffer(image_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if bgr is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to decode uploaded image. Please provide a valid JPEG/PNG/WEBP photo.",
            )

        height, width = bgr.shape[:2]
        if height < 160 or width < 160:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Image resolution is too low. Please upload a photo at least 160x160 pixels.",
            )

        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        blur_variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(np.mean(gray) / 255.0)
        if brightness < 0.12:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Image is too dark for accurate facial landmark analysis. Please use brighter lighting.",
            )

        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        landmarks = _detect_face_landmarks(rgb, min_confidence=0.55)
        if not landmarks:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No clear front-facing face detected. Please upload a well-lit front-facing photo.",
            )

        def pt(idx: int) -> tuple[float, float]:
            lm = landmarks[idx]
            return (lm.x * width, lm.y * height)

        forehead_left = pt(54)
        forehead_right = pt(284)
        cheek_left = pt(234)
        cheek_right = pt(454)
        jaw_left = pt(172)
        jaw_right = pt(397)
        forehead_mid = pt(10)
        glabella = pt(168)
        chin = pt(152)

        forehead_w = _euclidean(forehead_left, forehead_right)
        cheekbone_w = _euclidean(cheek_left, cheek_right)
        jawline_w = _euclidean(jaw_left, jaw_right)

        upper_third = _euclidean(forehead_mid, glabella)
        estimated_top_y = max(0.0, forehead_mid[1] - 0.85 * upper_third)
        face_length = _euclidean((forehead_mid[0], estimated_top_y), chin)

        if cheekbone_w <= 1e-3 or face_length <= 1e-3:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Detected face landmarks are incomplete. Please face the camera directly.",
            )

        length_to_width = face_length / cheekbone_w
        forehead_to_cheek = forehead_w / cheekbone_w
        jaw_to_cheek = jawline_w / cheekbone_w
        forehead_to_jaw = forehead_w / max(jawline_w, 1e-3)
        chin_angle = _angle_deg(jaw_left, chin, jaw_right)

        shape, confidence, shape_scores = self._classify_face_shape(
            length_to_width=length_to_width,
            forehead_to_cheek=forehead_to_cheek,
            jaw_to_cheek=jaw_to_cheek,
            forehead_to_jaw=forehead_to_jaw,
            chin_angle=chin_angle,
        )

        hair_chars = self._analyze_hair_region(
            bgr=bgr,
            top_y=int(estimated_top_y),
            cheek_left_x=int(cheek_left[0]),
            cheek_right_x=int(cheek_right[0]),
            declared_hair_type=declared_hair_type,
        )

        facial_proportions = {
            "forehead_width_px": round(forehead_w, 2),
            "cheekbone_width_px": round(cheekbone_w, 2),
            "jawline_width_px": round(jawline_w, 2),
            "face_length_px": round(face_length, 2),
            "length_to_width_ratio": round(length_to_width, 3),
            "forehead_to_cheek_ratio": round(forehead_to_cheek, 3),
            "jaw_to_cheek_ratio": round(jaw_to_cheek, 3),
            "forehead_to_jaw_ratio": round(forehead_to_jaw, 3),
            "jaw_chin_angle_deg": round(chin_angle, 2),
            "shape_probabilities": shape_scores,
        }

        analysis_metadata = {
            "engine": "mediapipe_face_mesh + opencv",
            "mediapipe_version": getattr(mp, "__version__", "unknown"),
            "opencv_version": cv2.__version__,
            "landmarks_detected": len(landmarks),
            "image_dimensions": {"width": width, "height": height},
            "lighting_brightness": round(brightness, 3),
            "sharpness_laplacian": round(blur_variance, 2),
        }

        anchor_landmarks = {
            "crown_top": (int(forehead_mid[0]), int(estimated_top_y)),
            "forehead_mid": (int(forehead_mid[0]), int(forehead_mid[1])),
            "temple_left": (int(forehead_left[0]), int(forehead_left[1])),
            "temple_right": (int(forehead_right[0]), int(forehead_right[1])),
            "cheek_left": (int(cheek_left[0]), int(cheek_left[1])),
            "cheek_right": (int(cheek_right[0]), int(cheek_right[1])),
            "chin": (int(chin[0]), int(chin[1])),
        }

        return FaceAnalysisResult(
            detected_face_shape=shape,
            confidence_score=confidence,
            facial_proportions=facial_proportions,
            hair_characteristics=hair_chars,
            analysis_metadata=analysis_metadata,
            anchor_landmarks=anchor_landmarks,
        )

    def _classify_face_shape(
        self,
        *,
        length_to_width: float,
        forehead_to_cheek: float,
        jaw_to_cheek: float,
        forehead_to_jaw: float,
        chin_angle: float,
    ) -> tuple[FaceShapeType, float, dict[str, float]]:
        scores: dict[FaceShapeType, float] = {
            FaceShapeType.OVAL: 0.0,
            FaceShapeType.ROUND: 0.0,
            FaceShapeType.SQUARE: 0.0,
            FaceShapeType.HEART: 0.0,
            FaceShapeType.OBLONG: 0.0,
            FaceShapeType.DIAMOND: 0.0,
        }

        scores[FaceShapeType.OVAL] += max(0.0, 1.0 - abs(length_to_width - 1.38) * 3.0)
        scores[FaceShapeType.OVAL] += max(0.0, 1.0 - abs(forehead_to_jaw - 1.12) * 2.5)

        scores[FaceShapeType.ROUND] += max(0.0, 1.0 - abs(length_to_width - 1.15) * 3.5)
        scores[FaceShapeType.ROUND] += 0.6 if chin_angle >= 122.0 else 0.1
        scores[FaceShapeType.ROUND] += 0.5 if jaw_to_cheek < 0.88 else 0.1

        # Square: compact/medium ratio (~1.12-1.36) with broad jaw close to forehead & cheekbone width
        square_ratio_fit = max(0.0, 1.0 - abs(length_to_width - 1.24) * 3.2)
        scores[FaceShapeType.SQUARE] += square_ratio_fit
        if length_to_width < 1.40:
            scores[FaceShapeType.SQUARE] += 0.9 if jaw_to_cheek >= 0.86 else 0.1
            scores[FaceShapeType.SQUARE] += 0.6 if abs(forehead_to_jaw - 1.0) <= 0.12 else 0.1

        # Heart: forehead noticeably wider than jawline, pointed chin
        scores[FaceShapeType.HEART] += max(0.0, min(1.2, (forehead_to_jaw - 1.10) * 3.0))
        scores[FaceShapeType.HEART] += 0.7 if chin_angle < 118.0 else 0.1
        scores[FaceShapeType.HEART] += 0.4 if forehead_to_cheek >= 0.88 else 0.0

        # Oblong: elongated face (ratio >= 1.45) with relatively uniform width
        scores[FaceShapeType.OBLONG] += max(0.0, min(1.8, (length_to_width - 1.40) * 5.5))
        scores[FaceShapeType.OBLONG] += 0.7 if abs(forehead_to_jaw - 1.05) <= 0.18 else 0.1

        cheek_prominence = (1.0 - forehead_to_cheek) + (1.0 - jaw_to_cheek)
        scores[FaceShapeType.DIAMOND] += max(0.0, min(1.5, cheek_prominence * 3.2))
        scores[FaceShapeType.DIAMOND] += 0.6 if chin_angle < 120.0 else 0.1

        total = sum(scores.values()) or 1.0
        probs = {shape.value: round(val / total, 4) for shape, val in scores.items()}
        best_shape = max(scores, key=lambda k: scores[k])

        sorted_vals = sorted(scores.values(), reverse=True)
        margin = (sorted_vals[0] - sorted_vals[1]) / total if len(sorted_vals) > 1 else 0.25
        confidence = round(min(0.98, max(0.65, 0.72 + margin * 1.4)), 4)

        return best_shape, confidence, probs

    def _analyze_hair_region(
        self,
        *,
        bgr: np.ndarray,
        top_y: int,
        cheek_left_x: int,
        cheek_right_x: int,
        declared_hair_type: str | None,
    ) -> dict[str, Any]:
        h, w = bgr.shape[:2]
        roi_y1 = max(0, top_y - int(0.18 * h))
        roi_y2 = max(roi_y1 + 12, top_y + 10)
        roi_x1 = max(0, cheek_left_x)
        roi_x2 = min(w, max(roi_x1 + 20, cheek_right_x))

        roi = bgr[roi_y1:roi_y2, roi_x1:roi_x2]
        if roi.size == 0:
            return {
                "hair_type": declared_hair_type or "straight",
                "density": "medium",
                "estimated_color": "dark",
                "source": "fallback_roi_empty",
            }

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        _, mean_s, mean_v = [float(x) for x in cv2.mean(hsv)[:3]]

        if mean_v < 65:
            color = "black"
        elif mean_v < 115 and mean_s > 35:
            color = "dark_brown"
        elif mean_v < 165 and mean_s > 45:
            color = "light_brown"
        elif mean_s <= 35 and mean_v >= 130:
            color = "grey_silver"
        else:
            color = "blonde_auburn"

        gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        sobel_x = cv2.Sobel(gray_roi, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(gray_roi, cv2.CV_64F, 0, 1, ksize=3)
        grad_ratio = float(np.mean(np.abs(sobel_y)) / (np.mean(np.abs(sobel_x)) + 1e-5))
        texture_energy = float(np.std(gray_roi))

        if declared_hair_type:
            inferred_type = declared_hair_type.lower().strip()
        elif grad_ratio > 1.15 and texture_energy > 34:
            inferred_type = "curly"
        elif texture_energy > 24:
            inferred_type = "wavy"
        else:
            inferred_type = "straight"

        dark_pixel_ratio = float(np.mean(hsv[:, :, 2] < 130))
        density = "high" if dark_pixel_ratio > 0.65 else ("medium" if dark_pixel_ratio > 0.35 else "fine")

        return {
            "hair_type": inferred_type,
            "density": density,
            "estimated_color": color,
            "texture_energy": round(texture_energy, 2),
            "directional_gradient_ratio": round(grad_ratio, 3),
        }


class RecommendationEngine:
    """Computes ranked hairstyle recommendations and human-readable explanations."""

    FACE_SHAPE_RATIONALE = {
        "oval": "Balanced oval proportions complement almost any cut while preserving natural symmetry.",
        "round": "Added crown volume and structured angles visually elongate and sharpen round contours.",
        "square": "Clean tapers and soft top texture highlight strong jawlines without adding excess width.",
        "heart": "Textured fringe and balanced side volume offset a wider forehead and tapered chin.",
        "oblong": "Moderate side volume and forward texture balance elongated vertical proportions.",
        "diamond": "Forehead texture and soft framing balance prominent cheekbones and a narrow jawline.",
    }

    def generate_for_analysis(
        self,
        db: Session,
        face_analysis: FaceAnalysis,
        top_k: int = 6,
    ) -> list[AIRecommendation]:
        hairstyles = list(
            db.scalars(
                select(Hairstyle).where(Hairstyle.is_active.is_(True), Hairstyle.deleted_at.is_(None))
            ).all()
        )
        if not hairstyles:
            return []

        detected_shape = face_analysis.detected_face_shape
        hair_type = str(face_analysis.hair_characteristics.get("hair_type", "straight")).lower()
        density = str(face_analysis.hair_characteristics.get("density", "medium")).lower()
        confidence_factor = float(face_analysis.confidence_score)

        scored: list[tuple[float, Hairstyle, str, dict]] = []

        for style in hairstyles:
            shape_values = [
                s.value if hasattr(s, "value") else str(s) for s in (style.suitable_face_shapes or [])
            ]
            hair_values = [h.lower() for h in (style.suitable_hair_types or [])]

            shape_match = detected_shape.value in shape_values
            hair_match = hair_type in hair_values

            face_score = 94.0 if shape_match else 58.0
            hair_score = 92.0 if hair_match else 64.0
            trend_bonus = 4.0 if style.is_trending else 1.5
            density_bonus = 3.0 if (density == "high" and style.hair_length.value != "short") else 1.5

            weighted = (face_score * 0.55) + (hair_score * 0.35) + trend_bonus + density_bonus
            final_score = round(min(99.0, max(50.0, weighted * (0.94 + 0.06 * confidence_factor))), 2)

            reasons: list[str] = []
            if shape_match:
                reasons.append(self.FACE_SHAPE_RATIONALE.get(detected_shape.value, ""))
            else:
                reasons.append(
                    f"Adaptable {style.category.value} silhouette that can be tailored by your barber for a {detected_shape.value} face."
                )

            if hair_match:
                reasons.append(f"Works naturally with {hair_type} hair texture ({style.maintenance_level} maintenance).")
            else:
                reasons.append(f"Stylable for {hair_type} hair with light finishing product.")

            explanation = " ".join(r for r in reasons if r)
            factors = {
                "face_shape_fit": round(face_score, 1),
                "hair_type_fit": round(hair_score, 1),
                "shape_matched": shape_match,
                "hair_type_matched": hair_match,
                "hair_density": density,
            }
            scored.append((final_score, style, explanation, factors))

        scored.sort(key=lambda item: (item[0], item[1].is_trending), reverse=True)
        selected_top = scored[:top_k]

        created_recs: list[AIRecommendation] = []
        for idx, (score, style, explanation, factors) in enumerate(selected_top, start=1):
            rec = AIRecommendation(
                face_analysis_id=face_analysis.id,
                user_id=face_analysis.user_id,
                hairstyle_id=style.id,
                match_score=Decimal(f"{score:.2f}"),
                rank_order=idx,
                explanation=explanation,
                matching_factors=factors,
                is_selected=(idx == 1),
            )
            db.add(rec)
            created_recs.append(rec)

        db.flush()
        return created_recs


class VirtualPreviewService:
    """Generates landmark-aligned hairstyle previews on the customer's uploaded face photo."""

    CATEGORY_PALETTES = {
        "fade": (24, 24, 28),
        "classic": (34, 28, 24),
        "modern": (28, 25, 22),
        "short": (30, 30, 34),
        "medium": (38, 30, 24),
        "long": (32, 24, 20),
        "trending": (26, 22, 22),
    }

    def generate_preview(
        self,
        original_image_bytes: bytes,
        hairstyle: Hairstyle,
    ) -> tuple[bytes, dict]:
        np_arr = np.frombuffer(original_image_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if bgr is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot decode original customer photo for virtual preview.",
            )

        height, width = bgr.shape[:2]
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        lm = _detect_face_landmarks(rgb, min_confidence=0.5)
        if not lm:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Face landmarks could not be aligned for virtual preview.",
            )

        def pt(idx: int) -> tuple[int, int]:
            return (int(lm[idx].x * width), int(lm[idx].y * height))

        forehead_mid = pt(10)
        glabella = pt(168)
        temple_l = pt(54)
        temple_r = pt(284)
        cheek_l = pt(234)
        cheek_r = pt(454)
        jaw_l = pt(172)
        jaw_r = pt(397)

        face_w = max(40, cheek_r[0] - cheek_l[0])
        upper_h = max(20, glabella[1] - forehead_mid[1])
        crown_y = max(0, forehead_mid[1] - int(upper_h * 1.15))

        overlay = bgr.copy()
        alpha_mask = np.zeros((height, width), dtype=np.float32)

        category = hairstyle.category.value
        length = hairstyle.hair_length.value
        base_color = self.CATEGORY_PALETTES.get(category, (28, 25, 22))

        mean_luma = float(np.mean(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)))
        tone_scale = max(0.75, min(1.25, mean_luma / 125.0))
        hair_bgr = tuple(int(min(255, c * tone_scale)) for c in base_color)

        center_x = (cheek_l[0] + cheek_r[0]) // 2
        crown_height = int(face_w * (0.42 if length == "long" else (0.34 if length == "medium" else 0.24)))
        if category in ("modern", "trending"):
            crown_height = int(crown_height * 1.18)

        top_y = max(0, crown_y - int(crown_height * 0.45))
        side_pad = int(face_w * (0.14 if length == "long" else 0.08))
        crown_pts = np.array(
            [
                [max(0, cheek_l[0] - side_pad), temple_l[1] + int(upper_h * 0.2)],
                [max(0, temple_l[0] - side_pad // 2), crown_y],
                [center_x - face_w // 4, top_y],
                [center_x, max(0, top_y - int(crown_height * 0.14))],
                [center_x + face_w // 4, top_y],
                [min(width - 1, temple_r[0] + side_pad // 2), crown_y],
                [min(width - 1, cheek_r[0] + side_pad), temple_r[1] + int(upper_h * 0.2)],
                [temple_r[0], forehead_mid[1] + (8 if category in ("fade", "short") else 16)],
                [forehead_mid[0], forehead_mid[1] + (14 if category == "trending" else 4)],
                [temple_l[0], forehead_mid[1] + (8 if category in ("fade", "short") else 16)],
            ],
            dtype=np.int32,
        )

        cv2.fillPoly(overlay, [crown_pts], hair_bgr)
        cv2.fillPoly(alpha_mask, [crown_pts], 0.78)

        if length == "long":
            for side_pts in (
                np.array(
                    [
                        [max(0, cheek_l[0] - side_pad), temple_l[1]],
                        [cheek_l[0] + 4, cheek_l[1]],
                        [jaw_l[0] - 2, jaw_l[1] + int(face_w * 0.32)],
                        [max(0, cheek_l[0] - side_pad - 6), jaw_l[1] + int(face_w * 0.34)],
                    ],
                    dtype=np.int32,
                ),
                np.array(
                    [
                        [min(width - 1, cheek_r[0] + side_pad), temple_r[1]],
                        [cheek_r[0] - 4, cheek_r[1]],
                        [jaw_r[0] + 2, jaw_r[1] + int(face_w * 0.32)],
                        [min(width - 1, cheek_r[0] + side_pad + 6), jaw_r[1] + int(face_w * 0.34)],
                    ],
                    dtype=np.int32,
                ),
            ):
                cv2.fillPoly(overlay, [side_pts], hair_bgr)
                cv2.fillPoly(alpha_mask, [side_pts], 0.72)
        elif category == "fade":
            for x1, x2 in ((max(0, cheek_l[0] - 6), temple_l[0]), (temple_r[0], min(width - 1, cheek_r[0] + 6))):
                cv2.rectangle(overlay, (x1, temple_l[1]), (x2, cheek_l[1]), (55, 55, 58), -1)
                cv2.rectangle(alpha_mask, (x1, temple_l[1]), (x2, cheek_l[1]), 0.32, -1)

        rng = np.random.default_rng(42)
        strand_noise = rng.integers(-14, 15, size=(height, width, 3), dtype=np.int16)
        textured = np.clip(overlay.astype(np.int16) + strand_noise, 0, 255).astype(np.uint8)

        alpha_blurred = cv2.GaussianBlur(alpha_mask, (19, 19), 0)[..., None]
        blended = textured.astype(np.float32) * alpha_blurred + bgr.astype(np.float32) * (1.0 - alpha_blurred)
        result_bgr = np.clip(blended, 0, 255).astype(np.uint8)

        ok, encoded = cv2.imencode(".jpg", result_bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        if not ok:
            raise HTTPException(status_code=500, detail="Failed to encode virtual preview image.")

        metadata = {
            "hairstyle_name": hairstyle.name,
            "category": category,
            "hair_length": length,
            "face_width_px": face_w,
            "crown_y_px": crown_y,
            "blend_method": "mediapipe_landmark_alpha_blend",
        }
        return encoded.tobytes(), metadata


ai_face_analyzer = AIFaceAnalyzer()
recommendation_engine = RecommendationEngine()
virtual_preview_service = VirtualPreviewService()
