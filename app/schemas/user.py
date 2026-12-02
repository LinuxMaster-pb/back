"""User request/response schemas."""

from datetime import datetime
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, model_validator

from app.schemas.base import BaseSchema


class UserOut(BaseSchema):
    id: int
    username: str
    email: str
    role: str
    email_verified: bool
    created_at: Optional[datetime] = None


class UpdateUserRequest(BaseSchema):
    username: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def reject_empty_body(cls, data):
        if isinstance(data, dict) and not data:
            raise ValueError("Request body must not be empty.")
        return data


class DeleteAccountRequest(BaseSchema):
    password: str


class DeleteAccountRequest(BaseSchema):
    password: str
