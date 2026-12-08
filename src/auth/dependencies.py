"""JWT authentication and role-based access control."""

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.auth.repository import get_user_by_id
from src.auth.schemas import UserResponse, UserRole
from src.auth.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> UserResponse:
    """Validate the JWT and retrieve the authenticated user."""

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError:
        raise unauthorized

    user = get_user_by_id(payload["sub"])

    if user is None:
        raise unauthorized

    return UserResponse(
        id=user["id"],
        username=user["username"],
        role=user["role"],
    )


def require_roles(*allowed_roles: UserRole):
    """Restrict endpoint access to authorized user roles."""

    def check_role(
        current_user: UserResponse = Depends(get_current_user),
    ) -> UserResponse:

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )

        return current_user

    return check_role