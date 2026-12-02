"""Authentication service — business rules and transaction boundaries."""

import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Request

from app.config import settings
from app.database import SessionLocal
from app.exceptions import (
    AccountDisabled,
    EmailAlreadyExists,
    EmailAlreadyVerified,
    EmailNotVerified,
    InvalidCredentials,
    InvalidCurrentPassword,
    InvalidRefreshToken,
    InvalidVerificationToken,
    PasswordPolicyViolation,
    RefreshTokenExpired,
    RefreshTokenRevoked,
    UserNotFound,
    UsernameAlreadyExists,
    ValidationError,
)
from app.models.user import User
from app.models.user_session import UserSession
from app.repositories.email_verification_repository import EmailVerificationRepository
from app.repositories.password_reset_repository import PasswordResetRepository
from app.repositories.user_repository import UserRepository
from app.repositories.user_session_repository import UserSessionRepository
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.schemas.auth import UserOut


def _new_user_out(user: User) -> UserOut:
    return UserOut.model_validate(user)


def register(db, username: str, email: str, password: str) -> UserOut:
    """Register a new user. Argon2id hash, uniqueness checks."""
    # Uniqueness checks
    if UserRepository.get_by_username(db, username):
        raise UsernameAlreadyExists()
    if UserRepository.get_by_email(db, email):
        raise EmailAlreadyExists()

    # Password policy
    _validate_password(password)

    user = User(
        username=username,
        email=email.lower(),
        password_hash=hash_password(password),
        role="USER",
        is_active=True,
        email_verified=not settings.email_verification_enabled,
    )
    UserRepository.create(db, user)

    # Create email verification record if verification is enabled.
    if settings.email_verification_enabled:
        from app.models.email_verification import EmailVerification

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.verification_token_expire_hours
        )
        verification = EmailVerification(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
        )
        EmailVerificationRepository.create(db, verification)

    db.commit()
    db.refresh(user)
    return _new_user_out(user)


def login(db, identifier: str, password: str, request: Request | None = None) -> dict:
    """Authenticate and issue access + refresh tokens."""
    user = UserRepository.get_by_identifier(db, identifier)
    if user is None or not verify_password(password, user.password_hash):
        # Never reveal whether username or password was incorrect.
        raise InvalidCredentials()

    if not user.is_active:
        raise AccountDisabled()

    if settings.email_verification_enabled and not user.email_verified:
        raise EmailNotVerified()

    # Revoke any existing sessions for this user? No — allow multiple sessions.
    # Create a new session + refresh token.
    refresh_token = create_refresh_token(str(user.id))
    access_token = create_access_token(str(user.id))
    expires_in = settings.access_token_expire_minutes * 60

    # Store refresh token session
    from app.models.user_session import UserSession

    session = UserSession(
        user_id=user.id,
        refresh_token=refresh_token,
        access_token_jti=None,
        user_agent=(request.headers.get("user-agent") if request else None),
        ip_address=(request.client.host if request and request.client else None),
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.refresh_token_expire_days),
    )
    UserSessionRepository.create(db, session)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "user": _new_user_out(user),
    }


def refresh(db, refresh_token: str) -> dict:
    """Rotate refresh tokens: validate, revoke old, issue new pair."""
    payload = decode_token(refresh_token)
    if payload is None:
        raise InvalidRefreshToken()

    if payload.get("type") != "refresh":
        raise InvalidRefreshToken()

    # Check expiry explicitly (decode_token raises on exp, but be defensive)
    exp = payload.get("exp")
    if exp and datetime.now(timezone.utc).timestamp() > exp:
        raise RefreshTokenExpired()

    session = UserSessionRepository.get_by_token(db, refresh_token)
    if session is None:
        # Token not found: could be revoked or never existed
        raise RefreshTokenRevoked()

    if session.is_revoked:
        raise RefreshTokenRevoked()

    user_id = int(payload["sub"])
    user = UserRepository.get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise RefreshTokenRevoked()

    # Rotate: revoke the old refresh token
    UserSessionRepository.revoke(db, session)

    # Issue new pair
    new_access_token = create_access_token(str(user.id))
    new_refresh_token = create_refresh_token(str(user.id))
    expires_in = settings.access_token_expire_minutes * 60

    new_session = UserSession(
        user_id=user.id,
        refresh_token=new_refresh_token,
        access_token_jti=None,
        user_agent=session.user_agent,
        ip_address=session.ip_address,
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.refresh_token_expire_days),
    )
    UserSessionRepository.create(db, new_session)
    db.commit()

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
    }


def logout(db, user_id: int, refresh_token: str | None = None) -> None:
    """Revoke the current session (and its refresh token)."""
    if refresh_token:
        session = UserSessionRepository.get_by_token(db, refresh_token)
        if session and session.user_id == user_id and not session.is_revoked:
            UserSessionRepository.revoke(db, session)
    db.commit()


def logout_all(db, user_id: int) -> None:
    """Revoke all active sessions for the current user."""
    UserSessionRepository.revoke_all_for_user(db, user_id)
    db.commit()


def get_me(db, user_id: int) -> UserOut:
    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        raise UserNotFound()
    return _new_user_out(user)


def verify_email(db, token: str) -> bool:
    """Verify an email using a verification token."""
    verification = EmailVerificationRepository.get_by_token(db, token)
    if verification is None:
        raise InvalidVerificationToken()

    if verification.is_used:
        raise EmailAlreadyVerified()

    if verification.expires_at < datetime.now(timezone.utc):
        raise VerificationTokenExpired()

    user = UserRepository.get_by_id(db, verification.user_id)
    if user is None:
        raise UserNotFound()

    if user.email_verified:
        raise EmailAlreadyVerified()

    user.email_verified = True
    UserRepository.update(db, user)
    EmailVerificationRepository.mark_used(db, verification)
    db.commit()
    return True


def resend_verification(db, email: str) -> None:
    """Resend verification email (no-op / always 202 to avoid enumeration)."""
    user = UserRepository.get_by_email(db, email)
    if user and not user.email_verified and settings.email_verification_enabled:
        EmailVerificationRepository.delete_unused_for_user(db, user.id)
        from app.models.email_verification import EmailVerification

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.verification_token_expire_hours
        )
        verification = EmailVerification(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
        )
        EmailVerificationRepository.create(db, verification)
        db.commit()
    # Intentionally do not reveal whether the email exists.


def forgot_password(db, email: str) -> None:
    """Issue a password reset token (always 202 to avoid enumeration)."""
    user = UserRepository.get_by_email(db, email)
    if user and user.is_active:
        PasswordResetRepository.delete_unused_for_user(db, user.id)
        from app.models.password_reset import PasswordReset

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.reset_token_expire_hours
        )
        reset = PasswordReset(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
        )
        PasswordResetRepository.create(db, reset)
        db.commit()
    # Intentionally do not reveal whether the account exists.


def reset_password(db, token: str, new_password: str) -> None:
    """Reset password using a reset token, then revoke all sessions."""
    _validate_password(new_password)

    reset = PasswordResetRepository.get_by_token(db, token)
    if reset is None:
        raise InvalidRefreshToken()  # reuse: invalid token

    if reset.is_used:
        raise InvalidRefreshToken()

    if reset.expires_at < datetime.now(timezone.utc):
        raise RefreshTokenExpired()

    user = UserRepository.get_by_id(db, reset.user_id)
    if user is None:
        raise UserNotFound()

    user.password_hash = hash_password(new_password)
    UserRepository.update(db, user)
    PasswordResetRepository.mark_used(db, reset)
    # Revoke all sessions after password reset
    UserSessionRepository.revoke_all_for_user(db, user.id)
    db.commit()


def change_password(db, user_id: int, current_password: str, new_password: str) -> None:
    """Change password for an authenticated user."""
    _validate_password(new_password)

    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        raise UserNotFound()

    if not verify_password(current_password, user.password_hash):
        raise InvalidCurrentPassword()

    if verify_password(new_password, user.password_hash):
        raise PasswordPolicyViolation(
            details={"new_password": "New password must differ from current password."}
        )

    user.password_hash = hash_password(new_password)
    UserRepository.update(db, user)
    # Revoke all sessions except current? Spec doesn't say; revoke all for safety.
    UserSessionRepository.revoke_all_for_user(db, user_id)
    db.commit()


def _validate_password(password: str) -> None:
    errors = {}
    if len(password) < 8:
        errors["password"] = "Password must be at least 8 characters."
    if len(password) > 128:
        errors["password"] = "Password must not exceed 128 characters."
    if errors:
        raise PasswordPolicyViolation(details=errors or None)
