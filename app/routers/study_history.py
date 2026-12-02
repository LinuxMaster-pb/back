"""Study history router — HTTP concerns only.

Endpoints:
- GET /api/v1/study-history (list user's study history)
- GET /api/v1/study-history/{historyId} (single study history item)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.study_history import StudyHistoryOut
from app.services import study_history_service

router = APIRouter(prefix="/study-history", tags=["study-history"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/", status_code=status.HTTP_200_OK)
def list_study_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    mode: str | None = Query(None, alias="mode"),
):
    items, total = study_history_service.list_study_history(
        db, current_user.id, page, page_size, mode
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/{history_id}", status_code=status.HTTP_200_OK)
def get_study_history_item(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = study_history_service.get_study_history_item(db, current_user.id, history_id)
    return _envelope(StudyHistoryOut.model_validate(result))