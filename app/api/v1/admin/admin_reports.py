"""Admin overview reports & analytics endpoint."""

from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.barber import Barber
from app.models.booking import Booking
from app.models.booking_service import BookingService as BookingServiceModel
from app.models.enums import PaymentStatus, RefundStatus
from app.models.face_analysis import FaceAnalysis
from app.models.hairstyle import Hairstyle
from app.models.payment import Payment
from app.models.refund import Refund
from app.models.user import User
from app.schema.admin import AdminOverviewReportResponse

router = APIRouter()


@router.get("/reports/overview", response_model=AdminOverviewReportResponse)
def get_admin_overview_report(db: Session = Depends(get_db)) -> AdminOverviewReportResponse:
    total_users = db.scalar(select(func.count(User.id)).where(User.deleted_at.is_(None))) or 0
    total_barbers = db.scalar(select(func.count(Barber.id)).where(Barber.deleted_at.is_(None))) or 0
    total_bookings = db.scalar(select(func.count(Booking.id))) or 0

    status_rows = db.execute(select(Booking.status, func.count(Booking.id)).group_by(Booking.status)).all()
    bookings_by_status = {row[0].value: int(row[1]) for row in status_rows}

    total_revenue = db.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(
            Payment.status.in_([PaymentStatus.CAPTURED, PaymentStatus.PARTIALLY_REFUNDED])
        )
    ) or Decimal("0.00")

    total_refunded = db.scalar(
        select(func.coalesce(func.sum(Refund.amount), 0)).where(Refund.status == RefundStatus.PROCESSED)
    ) or Decimal("0.00")

    total_analyses = (
        db.scalar(select(func.count(FaceAnalysis.id)).where(FaceAnalysis.deleted_at.is_(None))) or 0
    )

    shape_rows = db.execute(
        select(FaceAnalysis.detected_face_shape, func.count(FaceAnalysis.id))
        .where(FaceAnalysis.deleted_at.is_(None))
        .group_by(FaceAnalysis.detected_face_shape)
    ).all()
    face_shape_distribution = {row[0].value: int(row[1]) for row in shape_rows}

    top_service_rows = db.execute(
        select(
            BookingServiceModel.service_name_snapshot,
            func.count(BookingServiceModel.id).label("bookings_count"),
            func.coalesce(func.sum(BookingServiceModel.line_total), 0).label("revenue"),
        )
        .group_by(BookingServiceModel.service_name_snapshot)
        .order_by(func.count(BookingServiceModel.id).desc())
        .limit(5)
    ).all()

    top_hairstyle_rows = db.execute(
        select(Hairstyle.name, func.count(Booking.id).label("selected_count"))
        .join(Booking, Booking.hairstyle_id == Hairstyle.id)
        .group_by(Hairstyle.name)
        .order_by(func.count(Booking.id).desc())
        .limit(5)
    ).all()

    return AdminOverviewReportResponse(
        total_users=int(total_users),
        total_barbers=int(total_barbers),
        total_bookings=int(total_bookings),
        confirmed_bookings=bookings_by_status.get("confirmed", 0),
        completed_bookings=bookings_by_status.get("completed", 0),
        cancelled_bookings=bookings_by_status.get("cancelled", 0),
        total_revenue_inr=Decimal(str(total_revenue)),
        total_refunded_inr=Decimal(str(total_refunded)),
        total_face_analyses=int(total_analyses),
        bookings_by_status=bookings_by_status,
        face_shape_distribution=face_shape_distribution,
        top_services=[
            {"name": r[0], "bookings_count": int(r[1]), "revenue_inr": str(r[2])}
            for r in top_service_rows
        ],
        top_hairstyles=[{"name": r[0], "selected_count": int(r[1])} for r in top_hairstyle_rows],
    )
