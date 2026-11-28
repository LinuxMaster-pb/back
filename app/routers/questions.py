from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.config import Settings
from app.database.connection import get_db
from app.repositories.questions import QuestionRepository
from app.services.questions import QuestionService
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionResponse
from app.schemas.envelope import Envelope, ListEnvelope, Pagination


router = APIRouter(tags=["questions"])


def get_question_service(
    db=Depends(get_db), settings: Settings = Depends(get_settings)
) -> QuestionService:
    return QuestionService(db, settings)


@router.post(
    "/questions",
    status_code=201,
    response_model=Envelope,
    summary="Create question",
    description="Create a new question",
)
async def create_question(
    payload: QuestionCreate,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    question = service.create(payload)
    response = QuestionResponse(
        id=question.id,
        content=question.content,
        choices=question.choices,
        answer=question.answer,
        explanation=question.explanation,
        category_id=question.category_id,
    )
    return Envelope(data=response.model_dump())


@router.get(
    "/questions",
    response_model=ListEnvelope,
    summary="List questions",
    description="List all questions with pagination and filtering",
)
async def list_questions(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    keyword: str = Query(default=None, description="Search in question content"),
    categoryId: int = Query(default=None, alias="categoryId", description="Filter by category ID"),
    service: QuestionService = Depends(get_question_service),
) -> ListEnvelope:
    items, total = service.list(page=page, limit=limit, keyword=keyword, category_id=categoryId)
    from typing import cast
    response_items = [
        QuestionResponse(id=q.id, content=q.content, choices=q.choices, answer=q.answer, explanation=q.explanation, category_id=q.category_id)
        for q in items
    ]
    total_pages = (total + limit - 1) // limit if total > 0 else 0
    pagination = Pagination(page=page, limit=limit, total=total, total_pages=total_pages)
    return ListEnvelope(data=response_items, pagination=pagination)


@router.get(
    "/questions/{question_id}",
    response_model=Envelope,
    summary="Get question",
    description="Get a question by ID",
)
async def get_question(
    question_id: int,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    question = service.get(question_id)
    response = QuestionResponse(
        id=question.id,
        content=question.content,
        choices=question.choices,
        answer=question.answer,
        explanation=question.explanation,
        category_id=question.category_id,
    )
    return Envelope(data=response.model_dump())


@router.patch(
    "/questions/{question_id}",
    response_model=Envelope,
    summary="Update question",
    description="Update a question by ID",
)
async def update_question(
    question_id: int,
    payload: QuestionUpdate,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    question = service.update(question_id, payload)
    response = QuestionResponse(
        id=question.id,
        content=question.content,
        choices=question.choices,
        answer=question.answer,
        explanation=question.explanation,
        category_id=question.category_id,
    )
    return Envelope(data=response.model_dump())


@router.delete(
    "/questions/{question_id}",
    response_model=Envelope,
    summary="Delete question",
    description="Delete a question by ID",
)
async def delete_question(
    question_id: int,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    result = service.delete(question_id)
    return Envelope(data=result)
