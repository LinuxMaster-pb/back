"""Question router — HTTP concerns only.

Endpoints:
- GET /api/v1/questions (public - published only)
- GET /api/v1/questions/{questionId} (public - published only; answers shown to admins)
- POST /api/v1/questions (admin)
- PATCH /api/v1/questions/{questionId} (admin)
- DELETE /api/v1/questions/{questionId} (admin)
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_current_user_optional, get_db
from app.exceptions import InsufficientQuestions, InvalidQuestion
from app.models.user import User
from app.repositories.question_repository import QuestionRepository
from app.schemas.base import paginate
from app.schemas.question import (
    QuestionCreateRequest,
    QuestionOut,
    QuestionUpdateRequest,
)
from app.services import question_service

router = APIRouter(prefix="/questions", tags=["questions"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


def _is_admin(current_user: Optional[User]) -> bool:
    return current_user is not None and current_user.role in ("ADMIN", "SUPER_ADMIN")


@router.get("/", status_code=status.HTTP_200_OK)
def list_questions(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    category_id: Optional[int] = Query(None, alias="categoryId"),
    search: Optional[str] = Query(None, alias="search"),
    difficulty: Optional[str] = Query(None, alias="difficulty"),
    sort_by: str = Query("id", alias="sortBy"),
    sort_order: str = Query("asc", alias="sortOrder"),
    admin: bool = Query(False, alias="admin"),
):
    effective_admin = admin or _is_admin(current_user)
    items, total = question_service.list_questions(
        db,
        page=page,
        page_size=page_size,
        category_id=category_id,
        search=search,
        difficulty=difficulty,
        sort_by=sort_by,
        sort_order=sort_order,
        admin=effective_admin,
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/{question_id}", status_code=status.HTTP_200_OK)
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    admin = _is_admin(current_user)
    return _envelope(question_service.get_question(db, question_id, admin=admin))


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_question(
    payload: QuestionCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    return _envelope(
        question_service.create_question(db, payload, admin=True)
    )


@router.patch("/{question_id}", status_code=status.HTTP_200_OK)
def update_question(
    question_id: int,
    payload: QuestionUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    return _envelope(
        question_service.update_question(db, question_id, payload, admin=True)
    )


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    question_service.delete_question(db, question_id)
    return None
