"""Password hashing and JWT security utilities."""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from src.core.config import get_settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a plain-text password securely."""
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Verify a password against its stored hash."""
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def get_jwt_secret() -> str:
    """Retrieve and validate the JWT secret key."""
    settings = get_settings()

    if len(settings.jwt_secret_key.encode("utf-8")) < 32:
        raise RuntimeError(
            "JWT secret key must be at least 32 bytes."
        )

    if settings.jwt_algorithm != "HS256":
        raise RuntimeError(
            "Unsupported JWT algorithm."
        )

    return settings.jwt_secret_key


def create_access_token(user_id: str) -> str:
    """Generate a signed JWT access token."""
    settings = get_settings()

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.jwt_access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "type": "access",
    }

    return jwt.encode(
        payload,
        get_jwt_secret(),
        algorithm="HS256",
    )


def decode_access_token(token: str) -> dict:
    """Validate and decode a JWT access token."""
    payload = jwt.decode(
        token,
        get_jwt_secret(),
        algorithms=["HS256"],
        options={
            "require": ["sub", "iat", "exp", "type"]
        },
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError(
            "Invalid token type."
        )

    if not payload.get("sub"):
        raise jwt.InvalidTokenError(
            "Invalid token subject."
        )

    return payload