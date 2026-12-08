"""Pydantic schemas for authentication and authorization."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class UserRole(str, Enum):
    """Supported user roles."""

    FARMER = "farmer"
    ADMIN = "admin"


class UserRegister(BaseModel):
    """User registration request."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$",
    )

    password: str = Field(
        min_length=8,
        max_length=128,
        repr=False,
    )


class UserLogin(BaseModel):
    """User login request."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=50)

    password: str = Field(
        min_length=8,
        max_length=128,
        repr=False,
    )


class UserResponse(BaseModel):
    """Public user information."""

    id: str
    username: str
    role: UserRole


class TokenResponse(BaseModel):
    """JWT authentication response."""

    access_token: str
    token_type: str = "bearer"