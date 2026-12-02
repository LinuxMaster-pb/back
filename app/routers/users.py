"""User router — HTTP concerns only.

Endpoints:
- GET /api/v1/users/me
- PATCH /api/v1/users/me
- DELETE /api/v1/users/me
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.user import (
    DeleteAccountRequest,
    UpdateUserRequest,
    UserOut,
)
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/me", status_code=status.HTTP_200_OK)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_out = user_service.get_me(db, current_user.id)
    return _envelope(user_out)


@router.patch("/me", status_code=status.HTTP_200_OK)
def update_me(
    payload: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_out = user_service.update_me(db, current_user.id, payload)
    return _envelope(user_out)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(
    payload: DeleteAccountRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_service.delete_me(db, current_user.id, payload.password)
    return None
