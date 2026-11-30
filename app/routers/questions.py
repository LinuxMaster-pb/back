from fastapi import APIRouter, Depends, Query

from app.core.config import Settings, get_settings
from app.database.connection import get_db
from app.models.question import Question
from app.schemas.envelope import Envelope, ListEnvelope, Pagination
from app.schemas.question import QuestionCreate, QuestionResponse, QuestionUpdate
from app.services.questions import QuestionService

router = APIRouter(tags=["questions"])


def get_question_service(
    db=Depends(get_db), settings: Settings = Depends(get_settings)
) -> QuestionService:
    return QuestionService(db, settings)


def _to_question_response(question: Question) -> QuestionResponse:
    return QuestionResponse(
        id=question.id,
        content=question.content,
        choices=question.choices,
        answer=question.answer,
        explanation=question.explanation,
        category_id=question.category_id,
    )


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
    return Envelope(data=_to_question_response(question).model_dump(by_alias=True))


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
    response_items = [_to_question_response(q) for q in items]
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
    return Envelope(data=_to_question_response(question).model_dump(by_alias=True))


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
    return Envelope(data=_to_question_response(question).model_dump(by_alias=True))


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
