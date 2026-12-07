"""Password hashing and cryptographic reset token helpers."""

from __future__ import annotations

import hashlib
import secrets

import bcrypt


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def hash_reset_token(raw_token: str) -> str:
    """Return SHA-256 hex digest of a raw password reset token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_reset_token() -> tuple[str, str]:
    """Generate a URL-safe reset token and its SHA-256 digest."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_reset_token(raw)
