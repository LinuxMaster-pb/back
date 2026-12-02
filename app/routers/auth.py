"""Authentication router — HTTP concerns only.

Endpoints:
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- POST /api/v1/auth/refresh
- POST /api/v1/auth/logout
- POST /api/v1/auth/logout-all
- GET /api/v1/auth/me
- POST /api/v1/auth/verify-email
- POST /api/v1/auth/resend-verification
- POST /api/v1/auth/forgot-password
- POST /api/v1/auth/reset-password
- POST /api/v1/auth/change-password
- GET /api/v1/auth/sessions
- DELETE /api/v1/auth/sessions/{sessionId}
"""

from fastapi import APIRouter, Depends, Header, Request, Response, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.exceptions import SessionNotFound
from app.models.user import User
from app.repositories.user_session_repository import UserSessionRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    SessionOut,
    VerifyEmailRequest,
    ResendVerificationRequest,
)
from app.schemas.base import paginate
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    user_out = auth_service.register(
        db, payload.username, payload.email, payload.password
    )
    return _envelope({"user": user_out})


@router.post("/login", status_code=status.HTTP_200_OK)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    result = auth_service.login(db, payload.identifier, payload.password, request)
    return _envelope(
        {
            "accessToken": result["access_token"],
            "refreshToken": result["refresh_token"],
            "tokenType": result["token_type"],
            "expiresIn": result["expires_in"],
            "user": result["user"],
        }
    )


@router.post("/refresh", status_code=status.HTTP_200_OK)
def refresh(
    payload: RefreshRequest,
    db: Session = Depends(get_db),
):
    result = auth_service.refresh(db, payload.refresh_token)
    return _envelope(
        {
            "accessToken": result["access_token"],
            "refreshToken": result["refresh_token"],
            "tokenType": result["token_type"],
            "expiresIn": result["expires_in"],
        }
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    authorization: str | None = Header(None, alias="Authorization"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    refresh_token = None
    if authorization and authorization.startswith("Bearer "):
        refresh_token = authorization[len("Bearer ") :]
    auth_service.logout(db, current_user.id, refresh_token)
    response.status_code = status.HTTP_204_NO_CONTENT
    return None


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def logout_all(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    auth_service.logout_all(db, current_user.id)
    response.status_code = status.HTTP_204_NO_CONTENT
    return None


@router.get("/me", status_code=status.HTTP_200_OK)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_out = auth_service.get_me(db, current_user.id)
    return _envelope(user_out)


@router.post("/verify-email", status_code=status.HTTP_200_OK)
def verify_email(
    payload: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    verified = auth_service.verify_email(db, payload.token)
    return _envelope({"verified": verified})


@router.post("/resend-verification", status_code=status.HTTP_202_ACCEPTED)
def resend_verification(
    payload: ResendVerificationRequest,
    db: Session = Depends(get_db),
):
    auth_service.resend_verification(db, payload.email)
    return None


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db),
):
    auth_service.forgot_password(db, payload.email)
    return None


@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    auth_service.reset_password(db, payload.token, payload.new_password)
    return _envelope({"message": "Password has been reset."})


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    auth_service.change_password(
        db, current_user.id, payload.current_password, payload.new_password
    )
    return _envelope({"message": "Password has been changed."})


@router.get("/sessions", status_code=status.HTTP_200_OK)
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = 1,
    page_size: int = 20,
):
    items, total = UserSessionRepository.list_for_user(
        db, current_user.id, page, page_size
    )
    return _envelope(
        {
            "items": [SessionOut.model_validate(s) for s in items],
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    response: Response = None,
):
    session = UserSessionRepository.get_by_id(db, session_id)
    if session is None or session.user_id != current_user.id:
        raise SessionNotFound()
    if session.is_revoked:
        raise SessionNotFound()
    UserSessionRepository.revoke(db, session)
    db.commit()
    response.status_code = status.HTTP_204_NO_CONTENT
    return None
