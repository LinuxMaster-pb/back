"""Notice router — HTTP concerns only.

Endpoints:
- GET /api/v1/notices (list notices; public sees published only)
- GET /api/v1/notices/{noticeId} (notice detail)
- POST /api/v1/notices (admin - create)
- PATCH /api/v1/notices/{noticeId} (admin - update)
- DELETE /api/v1/notices/{noticeId} (admin - delete)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.notice import (
    NoticeCreateRequest,
    NoticeOut,
    NoticeUpdateRequest,
)
from app.services import notice_service

router = APIRouter(prefix="/notices", tags=["notices"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/", status_code=status.HTTP_200_OK)
def list_notices(
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    published_only: bool = Query(True, alias="publishedOnly"),
):
    items, total = notice_service.list_notices(
        db, page, page_size, published_only
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/{notice_id}", status_code=status.HTTP_200_OK)
def get_notice(
    notice_id: int,
    db: Session = Depends(get_db),
):
    result = notice_service.get_notice(db, notice_id)
    return _envelope(NoticeOut.model_validate(result))


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_notice(
    payload: NoticeCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    result = notice_service.create_notice(db, payload, current_user.id)
    return _envelope(NoticeOut.model_validate(result))


@router.patch("/{notice_id}", status_code=status.HTTP_200_OK)
def update_notice(
    notice_id: int,
    payload: NoticeUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    result = notice_service.update_notice(db, notice_id, payload, current_user.id)
    return _envelope(NoticeOut.model_validate(result))


@router.delete("/{notice_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    notice_service.delete_notice(db, notice_id, current_user.id)
    return None