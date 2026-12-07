"""Appointment confirmation and reminder dispatcher."""

from __future__ import annotations

import logging

from app.models.barber import Barber
from app.models.booking import Booking
from app.models.user import User
from app.services.email_services import send_transactional_email

logger = logging.getLogger("barbershop.notifications")


class NotificationService:
    """Dispatches booking confirmations, reschedule notices, and appointment reminders."""

    def send_booking_confirmation(self, *, user: User, booking: Booking, barber: Barber) -> None:
        logger.info(
            "BOOKING_CONFIRMED ref=%s user=%s barber=%s start=%s total_inr=%s",
            booking.booking_reference,
            user.email,
            barber.full_name,
            booking.booking_start.isoformat(),
            booking.total_amount,
        )
        send_transactional_email(
            to_email=user.email,
            subject=f"Appointment Confirmed: {booking.booking_reference}",
            body=f"Your appointment with {barber.full_name} is confirmed for {booking.booking_start.isoformat()}.",
        )

    def send_reschedule_notice(self, *, user: User, booking: Booking, barber: Barber) -> None:
        logger.info(
            "BOOKING_RESCHEDULED ref=%s user=%s barber=%s new_start=%s",
            booking.booking_reference,
            user.email,
            barber.full_name,
            booking.booking_start.isoformat(),
        )
        send_transactional_email(
            to_email=user.email,
            subject=f"Appointment Rescheduled: {booking.booking_reference}",
            body=f"Your appointment with {barber.full_name} has been moved to {booking.booking_start.isoformat()}.",
        )


notification_service = NotificationService()
