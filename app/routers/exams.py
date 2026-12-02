"""Examination router — HTTP concerns only.

Endpoints:
- POST /api/v1/exams (create exam)
- GET /api/v1/exams (list user's exams)
- GET /api/v1/exams/{examId} (exam details with questions)
- POST /api/v1/exams/{examId}/answers (save answer)
- POST /api/v1/exams/{examId}/submit (submit exam)
- GET /api/v1/exams/{examId}/result (exam result)
- DELETE /api/v1/exams/{examId} (delete exam)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.exam import (
    ExamCreateRequest,
    ExamDetailOut,
    ExamOut,
    ExamResultOut,
    ExamSaveAnswerRequest,
)
from app.services import exam_service

router = APIRouter(prefix="/exams", tags=["exams"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_exam(
    payload: ExamCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = exam_service.create_exam(db, current_user.id, payload)
    return _envelope(ExamOut.model_validate(result))


@router.get("/", status_code=status.HTTP_200_OK)
def list_exams(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    mode: str | None = Query(None, alias="mode"),
    status: str | None = Query(None, alias="status"),
):
    items, total = exam_service.list_exams(
        db, current_user.id, page, page_size, mode, status
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/{exam_id}", status_code=status.HTTP_200_OK)
def get_exam(
    exam_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = exam_service.get_exam_detail(db, exam_id, current_user.id)
    return _envelope(result)


@router.post("/{exam_id}/answers", status_code=status.HTTP_200_OK)
def save_answer(
    exam_id: int,
    payload: ExamSaveAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = exam_service.save_answer(db, exam_id, current_user.id, payload)
    return _envelope(result)


@router.post("/{exam_id}/submit", status_code=status.HTTP_200_OK)
def submit_exam(
    exam_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = exam_service.submit_exam(db, exam_id, current_user.id)
    return _envelope(ExamResultOut.model_validate(result))


@router.get("/{exam_id}/result", status_code=status.HTTP_200_OK)
def get_exam_result(
    exam_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = exam_service.get_exam_result(db, exam_id, current_user.id)
    return _envelope(ExamResultOut.model_validate(result))


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam(
    exam_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exam_service.delete_exam(db, exam_id, current_user.id)
    return None