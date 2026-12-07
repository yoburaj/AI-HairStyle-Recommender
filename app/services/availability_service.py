"""Barber schedule resolution, slot generation & conflict checking."""

from __future__ import annotations

import uuid
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.barber import Barber
from app.models.barber_availability import BarberAvailability
from app.models.booking import Booking
from app.models.enums import BookingStatus
from app.schema.barber import TimeSlotResponse


class AvailabilityService:
    """Computes effective barber working windows and conflict-free booking slots."""

    SLOT_STEP_MINUTES = 30

    @staticmethod
    def to_pg_dow(target_date: date) -> int:
        """Convert Python weekday (Mon=0..Sun=6) to PostgreSQL DOW (Sun=0..Sat=6)."""
        return (target_date.weekday() + 1) % 7

    def get_effective_windows(
        self,
        db: Session,
        barber_id: uuid.UUID,
        target_date: date,
    ) -> list[BarberAvailability]:
        specific_rows = list(
            db.scalars(
                select(BarberAvailability)
                .where(
                    BarberAvailability.barber_id == barber_id,
                    BarberAvailability.specific_date == target_date,
                )
                .order_by(BarberAvailability.start_time.asc())
            ).all()
        )
        if specific_rows:
            return [r for r in specific_rows if r.is_available and r.start_time and r.end_time]

        pg_dow = self.to_pg_dow(target_date)
        weekly_rows = list(
            db.scalars(
                select(BarberAvailability)
                .where(
                    BarberAvailability.barber_id == barber_id,
                    BarberAvailability.day_of_week == pg_dow,
                )
                .order_by(BarberAvailability.start_time.asc())
            ).all()
        )
        return [r for r in weekly_rows if r.is_available and r.start_time and r.end_time]

    def get_active_bookings_for_window(
        self,
        db: Session,
        barber_id: uuid.UUID,
        window_start: datetime,
        window_end: datetime,
        exclude_booking_id: uuid.UUID | None = None,
    ) -> list[Booking]:
        stmt = select(Booking).where(
            Booking.barber_id == barber_id,
            Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS]),
            Booking.booking_start < window_end,
            Booking.booking_end > window_start,
        )
        if exclude_booking_id is not None:
            stmt = stmt.where(Booking.id != exclude_booking_id)
        return list(db.scalars(stmt.order_by(Booking.booking_start.asc())).all())

    def ensure_slot_available(
        self,
        db: Session,
        barber: Barber,
        slot_start: datetime,
        slot_end: datetime,
        exclude_booking_id: uuid.UUID | None = None,
    ) -> None:
        settings = get_settings()
        tz = ZoneInfo(settings.SHOP_TIMEZONE)
        now_utc = datetime.now(timezone.utc)

        if slot_start.tzinfo is None:
            slot_start = slot_start.replace(tzinfo=tz)
        if slot_end.tzinfo is None:
            slot_end = slot_end.replace(tzinfo=tz)

        if slot_start <= now_utc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appointment start time must be in the future.",
            )

        local_start = slot_start.astimezone(tz)
        local_end = slot_end.astimezone(tz)
        if local_start.date() != local_end.date():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appointment cannot span across midnight.",
            )

        windows = self.get_effective_windows(db, barber.id, local_start.date())
        if not windows:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"{barber.full_name} is unavailable on {local_start.date().isoformat()}.",
            )

        within_shift = any(
            w.start_time <= local_start.time() and local_end.time() <= w.end_time
            for w in windows
            if w.start_time and w.end_time
        )
        if not within_shift:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Requested time slot is outside the barber's working hours.",
            )

        conflicts = self.get_active_bookings_for_window(
            db,
            barber.id,
            slot_start.astimezone(timezone.utc),
            slot_end.astimezone(timezone.utc),
            exclude_booking_id=exclude_booking_id,
        )
        if conflicts:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This time slot is already booked for the selected barber. Please choose another slot.",
            )

    def list_slots_for_date(
        self,
        db: Session,
        barber: Barber,
        target_date: date,
        duration_minutes: int,
    ) -> list[TimeSlotResponse]:
        settings = get_settings()
        tz = ZoneInfo(settings.SHOP_TIMEZONE)
        now_local = datetime.now(tz)

        windows = self.get_effective_windows(db, barber.id, target_date)
        if not windows:
            return []

        day_start = datetime.combine(target_date, time.min, tzinfo=tz).astimezone(timezone.utc)
        day_end = datetime.combine(target_date, time.max, tzinfo=tz).astimezone(timezone.utc)
        existing_bookings = self.get_active_bookings_for_window(db, barber.id, day_start, day_end)

        slots: list[TimeSlotResponse] = []
        step = timedelta(minutes=self.SLOT_STEP_MINUTES)
        duration = timedelta(minutes=duration_minutes)

        for window in windows:
            if not window.start_time or not window.end_time:
                continue
            cursor = datetime.combine(target_date, window.start_time, tzinfo=tz)
            window_end_dt = datetime.combine(target_date, window.end_time, tzinfo=tz)

            while cursor + duration <= window_end_dt:
                slot_end_dt = cursor + duration
                in_future = cursor > now_local
                cursor_utc = cursor.astimezone(timezone.utc)
                end_utc = slot_end_dt.astimezone(timezone.utc)
                has_overlap = any(
                    b.booking_start < end_utc and b.booking_end > cursor_utc
                    for b in existing_bookings
                )
                slots.append(
                    TimeSlotResponse(
                        start_time=cursor,
                        end_time=slot_end_dt,
                        display_label=f"{cursor.strftime('%I:%M %p')} - {slot_end_dt.strftime('%I:%M %p')}",
                        is_available=(in_future and not has_overlap),
                    )
                )
                cursor += step

        return slots


availability_service = AvailabilityService()
