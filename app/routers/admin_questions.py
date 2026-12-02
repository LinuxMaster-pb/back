"""Admin question router — admin-only question management.

Endpoints:
- PATCH /api/v1/admin/questions/{questionId}/status (admin)
- POST /api/v1/admin/questions/bulk-import (admin)
"""

from typing import Optional

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_db
from app.exceptions import InvalidQuestion, ValidationError
from app.models.question import Question
from app.models.category import Category
from app.schemas.question import QuestionCreateRequest, QuestionStatusRequest
from app.services import question_service

router = APIRouter(prefix="/admin/questions", tags=["admin-questions"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.patch("/{question_id}/status", status_code=status.HTTP_200_OK)
def update_question_status_admin(
    question_id: int,
    payload: QuestionStatusRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    return _envelope(
        question_service.update_question_status(db, question_id, payload.status)
    )


@router.post("/bulk-import", status_code=status.HTTP_200_OK)
def bulk_import_questions(
    payload: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    """Bulk import questions.

    Body: { "questions": [...], "mode": "ATOMIC" | "PARTIAL" }
    """
    questions_data = payload.get("questions", [])
    mode = payload.get("mode", "ATOMIC")

    if mode not in ("ATOMIC", "PARTIAL"):
        raise ValidationError('mode must be "ATOMIC" or "PARTIAL".')

    if not questions_data:
        raise ValidationError("questions list must not be empty.")

    created = 0
    failed = 0
    errors = []

    # Validate all questions up front
    validated = []
    for idx, q_data in enumerate(questions_data):
        try:
            q_req = QuestionCreateRequest(**q_data)
            # Validate category
            cat = db.query(Category).filter(Category.id == q_req.category_id).first()
            if cat is None:
                raise InvalidQuestion(f"Category {q_req.category_id} not found.")
            # Validate choices
            keys = [c.key for c in q_req.choices]
            if len(keys) != len(set(keys)):
                raise InvalidQuestion("Choice keys must be unique.")
            if q_req.answer not in keys:
                raise InvalidQuestion("Answer must reference one of the choice keys.")
            validated.append(q_req)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            errors.append(
                {"index": idx, "code": "INVALID_QUESTION", "message": str(exc)}
            )

    if mode == "ATOMIC" and failed > 0:
        # Roll back everything
        db.rollback()
        raise InvalidQuestion(
            f"ATOMIC import failed: {failed} record(s) invalid. Nothing was created."
        )

    # Create valid records
    for q_req in validated:
        try:
            question_service.create_question(db, q_req, admin=True)
            created += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            errors.append({"index": -1, "code": "INVALID_QUESTION", "message": str(exc)})

    db.commit()
    return _envelope(
        {
            "total": len(questions_data),
            "created": created,
            "failed": failed,
            "errors": errors,
        }
    )
