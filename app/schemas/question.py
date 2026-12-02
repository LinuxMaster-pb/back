"""Question request/response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import Field, model_validator

from app.schemas.base import BaseSchema


class ChoiceOut(BaseSchema):
    key: str
    text: str


class ChoiceCreate(BaseSchema):
    key: str
    text: str


class QuestionOut(BaseSchema):
    id: int
    category_id: int
    content: str
    choices: list[ChoiceOut]
    difficulty: str
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # Answer/explanation only exposed to admins or after submission.
    answer: Optional[str] = None
    explanation: Optional[str] = None


class QuestionCreateRequest(BaseSchema):
    category_id: int
    content: str = Field(min_length=1)
    choices: list[ChoiceCreate] = Field(min_length=2, max_length=10)
    answer: str = Field(min_length=1, max_length=10)
    explanation: Optional[str] = None
    difficulty: str = Field(default="NORMAL")
    status: str = Field(default="DRAFT")

    @model_validator(mode="after")
    def validate_answer_in_choices(self):
        choice_keys = {c.key for c in self.choices}
        if self.answer not in choice_keys:
            raise ValueError("Answer must reference one of the choice keys.")
        return self


class QuestionUpdateRequest(BaseSchema):
    category_id: Optional[int] = None
    content: Optional[str] = Field(default=None, min_length=1)
    choices: Optional[list[ChoiceCreate]] = Field(default=None, min_length=2, max_length=10)
    answer: Optional[str] = Field(default=None, min_length=1, max_length=10)
    explanation: Optional[str] = None
    difficulty: Optional[str] = None
    status: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def reject_empty_body(cls, data):
        if isinstance(data, dict) and not data:
            raise ValueError("Request body must not be empty.")
        return data

    @model_validator(mode="after")
    def validate_answer_if_provided(self):
        if self.answer is not None and self.choices is not None:
            choice_keys = {c.key for c in self.choices}
            if self.answer not in choice_keys:
                raise ValueError("Answer must reference one of the choice keys.")
        return self


class QuestionStatusRequest(BaseSchema):
    status: str
