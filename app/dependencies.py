"""FastAPI dependencies: database session and current-user authentication."""

from typing import Optional

from fastapi import Depends, Header, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.exceptions import InvalidRefreshToken, RefreshTokenExpired, RefreshTokenRevoked
from app.models.user import User
from app.models.user_session import UserSession
from app.repositories.user_session_repository import UserSessionRepository
from app.repositories.user_repository import UserRepository
from app.security import decode_token


def get_db():
    """Yield a SQLAlchemy session and close it when done."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the authenticated user from a Bearer access token.

    - Requires an `Authorization: Bearer <token>` header.
    - Validates the JWT signature, expiration, and type ("access").
    - Loads the user and enforces that the account is not disabled.
    - Never trusts role information supplied by the client.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authentication.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization[len("Bearer ") :]

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expired or invalid access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = UserRepository.get_by_id(db, int(user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled.",
        )

    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Alias for get_current_user; kept for explicit intent."""
    return current_user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require the current user to be ADMIN or SUPER_ADMIN."""
    if current_user.role not in ("ADMIN", "SUPER_ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required.",
        )
    return current_user


# Alias used by routers for clarity
get_admin_user = require_admin


def require_super_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require the current user to be SUPER_ADMIN."""
    if current_user.role != "SUPER_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin privileges required.",
        )
    return current_user


def get_current_user_optional(
    authorization: Optional[str] = Header(None, alias="Authorization"),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Resolve the authenticated user from a Bearer access token, or None.

    Unlike get_current_user, this never raises — it returns None when no
    valid token is present, allowing public endpoints to optionally tailor
    responses based on the caller's role.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        return None

    token = authorization[len("Bearer ") :]

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except JWTError:
        return None

    if payload.get("type") != "access":
        return None

    user_id = payload.get("sub")
    if user_id is None:
        return None

    user = UserRepository.get_by_id(db, int(user_id))
    if user is None or not user.is_active:
        return None

    return user


def get_current_session(
    authorization: Optional[str] = Header(None, alias="Authorization"),
    db: Session = Depends(get_db),
) -> Optional[UserSession]:
    """Resolve the current session from a Bearer refresh or access token.

    Returns None when no valid token is present (used by logout/logout-all
    which tolerate a missing token gracefully).
    """
    if authorization is None or not authorization.startswith("Bearer "):
        return None

    token = authorization[len("Bearer ") :]

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except JWTError:
        return None

    if payload.get("type") not in ("access", "refresh"):
        return None

    user_id = payload.get("sub")
    if user_id is None:
        return None

    session = UserSessionRepository.get_by_token(db, token)
    if session is None or session.is_revoked:
        return None

    return session
