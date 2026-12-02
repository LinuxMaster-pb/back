"""Examination request/response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import Field

from app.schemas.base import BaseSchema


class ExamChoiceOut(BaseSchema):
    key: str
    text: str


class ExamQuestionOut(BaseSchema):
    id: int
    position: int
    content: str
    choices: list[ExamChoiceOut]
    # correct_answer and explanation are only included for PRACTICE mode
    # or after submission; withheld during MOCK exams.
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None


class ExamCreateRequest(BaseSchema):
    mode: str = Field(default="PRACTICE")  # PRACTICE / MOCK
    question_count: int = Field(default=10, ge=1, le=100)
    category_id: Optional[int] = None
    difficulty: Optional[str] = None


class ExamOut(BaseSchema):
    id: int
    mode: str
    status: str
    total_questions: int
    answered_questions: int
    correct_answers: int
    incorrect_answers: int
    unanswered_questions: int
    score: int
    started_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


class ExamDetailOut(ExamOut):
    questions: list[ExamQuestionOut] = []


class ExamSaveAnswerRequest(BaseSchema):
    question_id: int
    selected_choice: Optional[str] = None


class ExamSubmitRequest(BaseSchema):
    pass


class ExamResultOut(BaseSchema):
    id: int
    exam_id: int
    total_questions: int
    answered_questions: int
    correct_answers: int
    incorrect_answers: int
    unanswered_questions: int
    score: int
    time_taken_seconds: int
    submitted_at: Optional[datetime] = None
    created_at: Optional[datetime] = None