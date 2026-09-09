"""
Authentication service helpers.

Includes password hashing, JWT creation/validation, and FastAPI dependencies
for current-user and current-admin access.
"""
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models.user import User

# ---------------------------------------------------------------------------
# Password hashing configuration using bcrypt rounds=12.
# ---------------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

# ---------------------------------------------------------------------------
# OAuth2 scheme used to extract tokens from Authorization: Bearer headers.
# ---------------------------------------------------------------------------

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

GENERIC_LOGIN_ERROR = "Invalid email or password"


# ---------------------------------------------------------------------------
# Password helpers
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Hash a password with bcrypt rounds=12."""
    return _pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Return whether a plain password matches the stored hash."""
    return _pwd_context.verify(plain, hashed)


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------

def create_access_token(
    user_id: uuid.UUID,
    is_admin: bool,
    password_changed_at: Optional[datetime],
) -> str:
    """
    Generate a JWT access token.

    Payload fields:
    - sub: str(user_id)
    - is_admin: bool
    - iat: issued-at time as a Unix timestamp
    - exp: expiry time, iat plus seven days by default
    - pwd_iat: latest password-change timestamp when present
    """
    settings = get_settings()
    now = datetime.now(tz=timezone.utc)
    expire = now + timedelta(days=settings.access_token_expire_days)

    payload: dict = {
        "sub": str(user_id),
        "is_admin": is_admin,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }

    if password_changed_at is not None:
        # Normalize to UTC before converting to a timestamp.
        if password_changed_at.tzinfo is None:
            password_changed_at = password_changed_at.replace(tzinfo=timezone.utc)
        payload["pwd_iat"] = int(password_changed_at.timestamp())

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict:
    """
    Decode and validate a JWT.

    :raises HTTPException 401: when the token is invalid or expired
    """
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def is_token_stale_after_password_change(
    payload: dict,
    password_changed_at: Optional[datetime],
) -> bool:
    """Return True when a JWT was issued before the user's latest password change."""
    if password_changed_at is None:
        return False

    issued_at: Optional[int] = payload.get("iat")
    if issued_at is None:
        return False

    changed_at = password_changed_at
    if changed_at.tzinfo is None:
        changed_at = changed_at.replace(tzinfo=timezone.utc)
    changed_at_ts = int(changed_at.timestamp())

    token_password_issued_at: Optional[int] = payload.get("pwd_iat")
    if token_password_issued_at is not None:
        return token_password_issued_at < changed_at_ts

    return issued_at <= changed_at_ts


# ---------------------------------------------------------------------------
# FastAPI dependencies
# ---------------------------------------------------------------------------

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    FastAPI dependency that extracts the current user from a JWT.

    Steps:
    1. Decode the token, raising 401 on failure.
    2. Load the User, raising 401 when not found.
    3. Check is_active, returning 403 for disabled accounts.
    4. Reject tokens issued before the latest password change.
    """
    payload = decode_access_token(token)

    user_id_str: Optional[str] = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing subject",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: invalid subject format",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )

    if is_token_stale_after_password_change(payload, user.password_changed_at):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalidated due to password change. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    FastAPI dependency that requires the current user to be an administrator.

    :raises HTTPException 403: when the user is not an administrator
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user
