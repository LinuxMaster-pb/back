from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.config import Settings
from app.database.connection import get_db
from app.repositories.questions import QuestionRepository
from app.services.questions import QuestionService
from app.schemas.quiz import QuizQuestionPublic, QuizSubmitRequest, QuizSubmitResponse
from app.schemas.envelope import Envelope, SimpleEnvelope


router = APIRouter(tags=["quiz"])


def get_question_service(
    db=Depends(get_db), settings: Settings = Depends(get_settings)
) -> QuestionService:
    return QuestionService(db, settings)


@router.get(
    "/questions",
    response_model=SimpleEnvelope,
    summary="Get quiz questions without answers",
    description="List quiz questions withholding answers and explanations. filtering by nonexistent categoryId returns 200 with empty data.",
)
async def quiz_question_list(
    categoryId: int = Query(default=None, alias="categoryId", description="Filter by category ID"),
    service: QuestionService = Depends(get_question_service),
) -> SimpleEnvelope:
    from app.models.question import Question as Q
    from sqlalchemy import select
    
    query = service.db.query(Q).filter(Q.is_deleted == False)
    
    if categoryId is not None:
        query = query.filter(Q.category_id == categoryId)
    
    questions = query.all()
    
    # Return public format without answers/explanations
    public_questions = [
        QuizQuestionPublic(
            id=q.id,
            content=q.content,
            choices=q.choices,
            category_id=q.category_id,
        ).model_dump(by_alias=True)
        for q in questions
    ]
    
    return SimpleEnvelope(data=public_questions)


@router.get(
    "/questions/{question_id}",
    response_model=Envelope,
    summary="Get quiz question by ID",
    description="Get a single quiz question without answer/explanation. Returns 404 if question not found.",
)
async def quiz_question_detail(
    question_id: int,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    from app.models.question import Question as Q
    from sqlalchemy import select
    
    stmt = select(Q).filter(Q.id == question_id, Q.is_deleted == False)
    result = service.db.execute(stmt)
    question = result.scalar_one_or_none()
    
    if not question:
        from app.core.exceptions import NotFoundError as NFE
        raise NFE("QUESTION_NOT_FOUND")
    
    # Return public format without answers/explanations
    public = QuizQuestionPublic(
        id=question.id,
        content=question.content,
        choices=question.choices,
        category_id=question.category_id,
    )
    
    return Envelope(data=public.model_dump(by_alias=True))


@router.post(
    "/submit",
    response_model=Envelope,
    summary="Submit quiz answer",
    description="Submit a selected choice for a quiz question. Validates selectedChoice range and question existence.",
)
async def quiz_submit(
    payload: QuizSubmitRequest,
    service: QuestionService = Depends(get_question_service),
) -> Envelope:
    from app.models.question import Question as Q
    from sqlalchemy import select
    
    # Find the question
    stmt = select(Q).filter(Q.id == payload.question_id, Q.is_deleted == False)
    result = service.db.execute(stmt)
    question = result.scalar_one_or_none()
    
    if not question:
        from app.core.exceptions import NotFoundError as NFE
        raise NFE("QUESTION_NOT_FOUND")
    
    # Validate selected_choice range
    if payload.selected_choice < 1 or payload.selected_choice > len(question.choices):
        from app.core.exceptions import BadRequestError as BE
        raise BE("INVALID_SELECTED_CHOICE")
    
    # Determine if correct
    is_correct = payload.selected_choice == question.answer
    
    # Return result - no explanation per spec
    correct_answer = question.answer
    
    # Build response without explanation in data, but include it in envelope
    response_data = {
        "questionId": question.id,
        "isCorrect": is_correct,
        "correctAnswer": correct_answer,
    }
    
    return Envelope(data=response_data)
