from typing import List, Optional
from pydantic import BaseModel, Field, validator


class QuestionCreate(BaseModel):
    content: str = Field(min_length=1)
    choices: List[str] = Field(min_length=2)
    answer: int = Field(ge=1)
    explanation: str = Field(min_length=1)
    category_id: int = Field(serialization_alias="categoryId", validation_alias="categoryId")
    model_config = {"populate_by_name": True}

    @validator("content")
    def reject_blank_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Content must not be blank")
        return value

    @validator("choices")
    def reject_choices_with_blank_items(cls, value: List[str]) -> List[str]:
        for item in value:
            if not item.strip():
                raise ValueError("Choices must not contain blank items")
        return value


class QuestionUpdate(BaseModel):
    content: Optional[str] = Field(default=None, min_length=1)
    choices: Optional[List[str]] = Field(default=None, min_length=2)
    answer: Optional[int] = Field(default=None, ge=1)
    explanation: Optional[str] = Field(default=None, min_length=1)
    category_id: Optional[int] = Field(default=None, serialization_alias="categoryId", validation_alias="categoryId")
    model_config = {"populate_by_name": True}

    @validator("content", pre=True)
    def reject_blank_content_pre(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and (value.strip() == "" or value.strip() is None):
            raise ValueError("Content must not be blank")
        return value

    @validator("choices", pre=True)
    def reject_choices_blank_items_pre(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        if value is not None:
            for item in value:
                if not item.strip():
                    raise ValueError("Choices must not contain blank items")
        return value

    @validator("answer", pre=True)
    def answer_range_pre(cls, value: Optional[int], values: dict) -> Optional[int]:
        choices = values.get("choices") or []
        if value is not None and (value < 1 or value > len(choices)):
            raise ValueError("answer must be between 1 and the number of choices")
        return value

    @validator("explanation", pre=True)
    def explanation_non_blank_pre(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and (value.strip() == "" or value.strip() is None):
            raise ValueError("Explanation must not be blank")
        return value


class QuestionResponse(BaseModel):
    id: int
    content: str
    choices: List[str]
    answer: int
    explanation: str
    category_id: int = Field(serialization_alias="categoryId")

    model_config = {"from_attributes": True}
