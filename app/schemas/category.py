from typing import Optional
from pydantic import BaseModel, Field, field_validator


class CategoryCreate(BaseModel):
    name: str = Field(max_length=100)

    @field_validator("name")
    @classmethod
    def reject_empty_or_whitespace(cls, value: str) -> str:
        if value.strip() != value or not value.strip():
            raise ValueError("Name must not be empty or whitespace-only")
        return value


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)

    @field_validator("name")
    @classmethod
    def reject_empty_or_whitespace_if_provided(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if value.strip() != value or not value.strip():
            raise ValueError("Name must not be empty or whitespace-only")
        return value


class CategoryResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}