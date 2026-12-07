"""Unit tests for JWT security, password hashing, and Razorpay HMAC signature verification."""

import hashlib
import hmac
import uuid

from app.services.payment_service import PaymentService
from app.utils.hashing import (
    generate_reset_token,
    hash_password,
    hash_reset_token,
    verify_password,
)
from app.utils.jwt_token import create_access_token, decode_jwt_token


def test_password_hashing_and_verification() -> None:
    hashed = hash_password("StrongPass!2026")
    assert hashed != "StrongPass!2026"
    assert verify_password("StrongPass!2026", hashed) is True
    assert verify_password("WrongPass!2026", hashed) is False


def test_jwt_access_token_roundtrip() -> None:
    uid = uuid.uuid4()
    token = create_access_token(uid, "customer")
    decoded = decode_jwt_token(token, expected_type="access")
    assert decoded["sub"] == str(uid)
    assert decoded["role"] == "customer"


def test_reset_token_digest_matches() -> None:
    raw, digest = generate_reset_token()
    assert hash_reset_token(raw) == digest


def test_razorpay_hmac_signature_verification() -> None:
    secret = "rzp_test_secret_123456"
    order_id = "order_ABC123"
    payment_id = "pay_XYZ789"
    valid_sig = hmac.new(
        secret.encode("utf-8"),
        f"{order_id}|{payment_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    assert (
        PaymentService.verify_hmac_signature(
            order_id=order_id,
            payment_id=payment_id,
            signature=valid_sig,
            key_secret=secret,
        )
        is True
    )
    assert (
        PaymentService.verify_hmac_signature(
            order_id=order_id,
            payment_id=payment_id,
            signature="tampered_signature",
            key_secret=secret,
        )
        is False
    )


def test_razorpay_webhook_signature_verification() -> None:
    webhook_secret = "whsec_test_999"
    body = b'{"event":"payment.captured"}'
    sig = hmac.new(webhook_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()

    assert PaymentService.verify_webhook_signature(body=body, signature=sig, webhook_secret=webhook_secret) is True
    assert (
        PaymentService.verify_webhook_signature(body=body, signature="bad", webhook_secret=webhook_secret)
        is False
    )
