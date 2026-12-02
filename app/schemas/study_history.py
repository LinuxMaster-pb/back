"""Study history request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class StudyHistoryOut(BaseSchema):
    id: int
    mode: str
    score: int
    total_questions: int
    answered_questions: int
    correct_answers: int
    duration_minutes: int
    created_at: Optional[datetime] = None