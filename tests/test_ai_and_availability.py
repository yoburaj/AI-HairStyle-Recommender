"""Unit tests for AI face shape classification and PostgreSQL DOW conversion."""

from datetime import date

from app.models.enums import FaceShapeType
from app.services.availability_service import AvailabilityService
from app.utils.AI_model import AIFaceAnalyzer


def test_face_shape_classification_covers_all_six_shapes() -> None:
    analyzer = AIFaceAnalyzer()

    oval, _, _ = analyzer._classify_face_shape(
        length_to_width=1.38,
        forehead_to_cheek=0.92,
        jaw_to_cheek=0.82,
        forehead_to_jaw=1.12,
        chin_angle=120.0,
    )
    assert oval == FaceShapeType.OVAL

    round_shape, _, _ = analyzer._classify_face_shape(
        length_to_width=1.14,
        forehead_to_cheek=0.88,
        jaw_to_cheek=0.82,
        forehead_to_jaw=1.07,
        chin_angle=132.0,
    )
    assert round_shape == FaceShapeType.ROUND

    square, _, _ = analyzer._classify_face_shape(
        length_to_width=1.24,
        forehead_to_cheek=0.94,
        jaw_to_cheek=0.93,
        forehead_to_jaw=1.01,
        chin_angle=128.0,
    )
    assert square == FaceShapeType.SQUARE

    heart, _, _ = analyzer._classify_face_shape(
        length_to_width=1.34,
        forehead_to_cheek=0.95,
        jaw_to_cheek=0.72,
        forehead_to_jaw=1.35,
        chin_angle=110.0,
    )
    assert heart == FaceShapeType.HEART

    oblong, _, _ = analyzer._classify_face_shape(
        length_to_width=1.62,
        forehead_to_cheek=0.92,
        jaw_to_cheek=0.88,
        forehead_to_jaw=1.05,
        chin_angle=124.0,
    )
    assert oblong == FaceShapeType.OBLONG

    diamond, _, _ = analyzer._classify_face_shape(
        length_to_width=1.36,
        forehead_to_cheek=0.76,
        jaw_to_cheek=0.74,
        forehead_to_jaw=1.03,
        chin_angle=112.0,
    )
    assert diamond == FaceShapeType.DIAMOND


def test_python_date_to_pg_dow() -> None:
    # 2026-12-06 is Sunday -> PG DOW 0; 2026-12-07 is Monday -> PG DOW 1
    assert AvailabilityService.to_pg_dow(date(2026, 12, 6)) == 0
    assert AvailabilityService.to_pg_dow(date(2026, 12, 7)) == 1
    assert AvailabilityService.to_pg_dow(date(2026, 12, 12)) == 6
