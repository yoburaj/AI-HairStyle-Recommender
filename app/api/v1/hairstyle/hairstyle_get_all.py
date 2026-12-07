"""List hairstyle catalogue with category, length, face shape & hair type filters."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.enums import FaceShapeType, HairLengthType, HairstyleCategory
from app.models.hairstyle import Hairstyle
from app.schema.hairstyle import HairstyleResponse

router = APIRouter()


@router.get("", response_model=list[HairstyleResponse])
def list_hairstyles(
    category: HairstyleCategory | None = Query(default=None),
    hair_length: HairLengthType | None = Query(default=None),
    face_shape: FaceShapeType | None = Query(default=None),
    hair_type: str | None = Query(default=None),
    trending_only: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[HairstyleResponse]:
    stmt = select(Hairstyle).where(Hairstyle.is_active.is_(True), Hairstyle.deleted_at.is_(None))
    if category is not None:
        stmt = stmt.where(Hairstyle.category == category)
    if hair_length is not None:
        stmt = stmt.where(Hairstyle.hair_length == hair_length)
    if trending_only:
        stmt = stmt.where(Hairstyle.is_trending.is_(True))
    if face_shape is not None:
        stmt = stmt.where(Hairstyle.suitable_face_shapes.any(face_shape))
    if hair_type is not None:
        stmt = stmt.where(Hairstyle.suitable_hair_types.any(hair_type.lower().strip()))

    rows = list(db.scalars(stmt.order_by(Hairstyle.is_trending.desc(), Hairstyle.name.asc())).all())
    return [HairstyleResponse.model_validate(r) for r in rows]
