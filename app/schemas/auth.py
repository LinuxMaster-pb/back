"""Authentication request/response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import Field, EmailStr

from app.schemas.base import BaseSchema


class UserOut(BaseSchema):
    id: int
    username: str
    email: str
    role: str
    email_verified: bool
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------
class RegisterRequest(BaseSchema):
    username: str = Field(min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterResponse(BaseSchema):
    user: UserOut


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------
class LoginRequest(BaseSchema):
    identifier: str = Field(min_length=1, description="Username or email")
    password: str = Field(min_length=1)


class LoginResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    user: UserOut


# ---------------------------------------------------------------------------
# Refresh
# ---------------------------------------------------------------------------
class RefreshRequest(BaseSchema):
    refresh_token: str = Field(min_length=1)


class RefreshResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int


# ---------------------------------------------------------------------------
# Email verification
# ---------------------------------------------------------------------------
class VerifyEmailRequest(BaseSchema):
    token: str = Field(min_length=1)


class VerifyEmailResponse(BaseSchema):
    verified: bool


class ResendVerificationRequest(BaseSchema):
    email: EmailStr


# ---------------------------------------------------------------------------
# Forgot / Reset password
# ---------------------------------------------------------------------------
class ForgotPasswordRequest(BaseSchema):
    email: EmailStr


class ResetPasswordRequest(BaseSchema):
    token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


# ---------------------------------------------------------------------------
# Change password
# ---------------------------------------------------------------------------
class ChangePasswordRequest(BaseSchema):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


# ---------------------------------------------------------------------------
# Sessions
# ---------------------------------------------------------------------------
class SessionOut(BaseSchema):
    id: int
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_revoked: bool
