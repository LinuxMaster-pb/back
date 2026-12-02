"""Wrong answer request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class WrongAnswerOut(BaseSchema):
    id: int
    question_id: int
    selected_choice: str
    correct_answer: str
    resolved: bool
    attempt_count: int
    last_incorrect_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None