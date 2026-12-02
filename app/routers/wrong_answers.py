"""Wrong answers router — HTTP concerns only.

Endpoints:
- GET /api/v1/wrong-answers (list user's wrong answers)
- PATCH /api/v1/wrong-answers/{wrongAnswerId}/resolve (mark as resolved)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.wrong_answer import WrongAnswerOut
from app.services import wrong_answer_service

router = APIRouter(prefix="/wrong-answers", tags=["wrong-answers"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/", status_code=status.HTTP_200_OK)
def list_wrong_answers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    resolved: bool | None = Query(None, alias="resolved"),
):
    items, total = wrong_answer_service.list_wrong_answers(
        db, current_user.id, page, page_size, resolved
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.patch("/{wrong_answer_id}/resolve", status_code=status.HTTP_200_OK)
def resolve_wrong_answer(
    wrong_answer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = wrong_answer_service.resolve_wrong_answer(
        db, current_user.id, wrong_answer_id
    )
    return _envelope(WrongAnswerOut.model_validate(result))