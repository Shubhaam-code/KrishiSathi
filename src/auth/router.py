"""Authentication and authorization API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from src.auth.dependencies import get_current_user, require_roles
from src.auth.repository import (
    UserAlreadyExistsError,
    create_user,
    delete_user_by_id,
    get_user_by_login,
)
from src.auth.schemas import (
    BuyerRegister,
    UserRegister,
    UserLogin,
    UserResponse,
    UserRole,
    TokenResponse,
)
from src.database import get_db_session
from src.models import User as DomainUser, UserRole as DomainUserRole
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_jwt_secret,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

# Used to reduce username enumeration through login timing.
DUMMY_PASSWORD_HASH = hash_password("unused-dummy-password")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(data: UserRegister) -> UserResponse:
    """Register a new farmer account (username, email and password)."""

    get_jwt_secret()

    try:
        user = create_user(
            username=data.username,
            password_hash=hash_password(data.password),
            email=str(data.email),
        )
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    return UserResponse(**user)


@router.post(
    "/register/buyer",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_buyer(
    data: BuyerRegister,
    session: AsyncSession = Depends(get_db_session),
) -> UserResponse:
    """Register a buyer using shared password/JWT auth and link its domain account."""
    get_jwt_secret()
    buyer_password_hash = hash_password(data.password)
    try:
        auth_user = create_user(
            username=data.username,
            password_hash=buyer_password_hash,
            role=UserRole.BUYER,
            email=str(data.email),
        )
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    try:
        domain_user = DomainUser(
            auth_user_id=auth_user["id"],
            full_name=data.full_name,
            email=str(data.email),
            phone=data.phone,
            password_hash=buyer_password_hash,
            role=DomainUserRole.BUYER,
            state=data.state,
            district=data.district,
            preferred_language=data.preferred_language,
        )
        session.add(domain_user)
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        delete_user_by_id(auth_user["id"])
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A buyer account with this email or phone already exists.",
        ) from exc
    except Exception:
        await session.rollback()
        delete_user_by_id(auth_user["id"])
        raise

    return UserResponse(**auth_user)


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(data: UserLogin) -> TokenResponse:
    """Authenticate with username or email and generate a JWT token."""

    user = get_user_by_login(data.username)

    stored_hash = (
        user["password_hash"]
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    valid_password = verify_password(
        data.password,
        stored_hash,
    )

    if user is None or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username/email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(user["id"])

    return TokenResponse(access_token=token)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_profile(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Return the authenticated user's profile."""

    return current_user


@router.get("/admin")
def admin_access(
    current_user: UserResponse = Depends(
        require_roles(UserRole.ADMIN)
    ),
) -> dict:
    """Demonstrate admin-only endpoint protection."""

    return {
        "message": "Admin access granted.",
        "username": current_user.username,
    }
