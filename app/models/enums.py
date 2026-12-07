"""PostgreSQL ENUM definitions shared across ORM models."""

from __future__ import annotations

import enum

from sqlalchemy.dialects.postgresql import ENUM


class UserRole(str, enum.Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"


class FaceShapeType(str, enum.Enum):
    OVAL = "oval"
    ROUND = "round"
    SQUARE = "square"
    HEART = "heart"
    OBLONG = "oblong"
    DIAMOND = "diamond"


class HairstyleCategory(str, enum.Enum):
    CLASSIC = "classic"
    MODERN = "modern"
    FADE = "fade"
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"
    TRENDING = "trending"


class HairLengthType(str, enum.Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"


class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"
    NO_SHOW = "no_show"


class PaymentModeType(str, enum.Enum):
    ONLINE = "online"
    PAY_LATER = "pay_later"


class PaymentMethodType(str, enum.Enum):
    UPI = "upi"
    CARD = "card"
    NETBANKING = "netbanking"
    WALLET = "wallet"
    EMI = "emi"


class PaymentStatus(str, enum.Enum):
    CREATED = "created"
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class RefundStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


def _enum_values(enum_cls: type[enum.Enum]) -> list[str]:
    return [member.value for member in enum_cls]


user_role_enum = ENUM(UserRole, name="user_role", values_callable=_enum_values, create_type=True)
face_shape_enum = ENUM(FaceShapeType, name="face_shape_type", values_callable=_enum_values, create_type=True)
hairstyle_category_enum = ENUM(
    HairstyleCategory, name="hairstyle_category", values_callable=_enum_values, create_type=True
)
hair_length_enum = ENUM(HairLengthType, name="hair_length_type", values_callable=_enum_values, create_type=True)
booking_status_enum = ENUM(BookingStatus, name="booking_status", values_callable=_enum_values, create_type=True)
payment_mode_enum = ENUM(PaymentModeType, name="payment_mode_type", values_callable=_enum_values, create_type=True)
payment_method_enum = ENUM(
    PaymentMethodType, name="payment_method_type", values_callable=_enum_values, create_type=True
)
payment_status_enum = ENUM(PaymentStatus, name="payment_status", values_callable=_enum_values, create_type=True)
refund_status_enum = ENUM(RefundStatus, name="refund_status", values_callable=_enum_values, create_type=True)
