"""Pydantic schemas for authentication and authorization."""

from enum import Enum

import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def _validate_password_strength(password: str) -> str:
    """Require at least one letter and one digit on top of the length limits."""
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValueError("Password must contain at least one letter and one number.")
    return password


class UserRole(str, Enum):
    """Supported user roles."""

    FARMER = "farmer"
    BUYER = "buyer"
    ADMIN = "admin"


class UserRegister(BaseModel):
    """User registration request."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$",
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
        repr=False,
    )

    _check_password = field_validator("password")(_validate_password_strength)


class BuyerRegister(BaseModel):
    """Buyer identity details needed to provision the existing auth and domain stores."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=8, max_length=128, repr=False)
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    state: str = Field(min_length=1, max_length=80)
    district: str = Field(min_length=1, max_length=80)
    preferred_language: str = Field(default="en", pattern="^(en|hi)$")

    _check_password = field_validator("password")(_validate_password_strength)


class UserLogin(BaseModel):
    """User login request. ``username`` accepts either the username or the account email."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=254)

    password: str = Field(
        min_length=8,
        max_length=128,
        repr=False,
    )


class UserResponse(BaseModel):
    """Public user information."""

    id: str
    username: str
    email: str | None = None
    role: UserRole


class TokenResponse(BaseModel):
    """JWT authentication response."""

    access_token: str
    token_type: str = "bearer"
