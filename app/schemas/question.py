from typing import List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class QuestionCreate(BaseModel):
    content: str = Field(min_length=1)
    choices: List[str] = Field(min_length=2)
    answer: int = Field(ge=1)
    explanation: str = Field(min_length=1)
    category_id: int = Field(serialization_alias="categoryId", validation_alias="categoryId")
    model_config = {"populate_by_name": True}

    @field_validator("content", "explanation")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field must not be blank")
        return value

    @field_validator("choices")
    @classmethod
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
    category_id: Optional[int] = Field(
        default=None, serialization_alias="categoryId", validation_alias="categoryId"
    )
    model_config = {"populate_by_name": True}

    @field_validator("content", "explanation")
    @classmethod
    def reject_blank_text_if_provided(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not value.strip():
            raise ValueError("Field must not be blank")
        return value

    @field_validator("choices")
    @classmethod
    def reject_choices_blank_items_if_provided(
        cls, value: Optional[List[str]]
    ) -> Optional[List[str]]:
        if value is not None:
            for item in value:
                if not item.strip():
                    raise ValueError("Choices must not contain blank items")
        return value

    @model_validator(mode="after")
    def check_answer_range_when_both_provided(self) -> "QuestionUpdate":
        if self.answer is not None and self.choices is not None:
            if self.answer < 1 or self.answer > len(self.choices):
                raise ValueError("answer must be between 1 and the number of choices")
        return self


class QuestionResponse(BaseModel):
    id: int
    content: str
    choices: List[str]
    answer: int
    explanation: str
    category_id: int = Field(serialization_alias="categoryId")

    model_config = {"from_attributes": True, "populate_by_name": True}
