"""Bookmark request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class BookmarkOut(BaseSchema):
    id: int
    question_id: int
    created_at: Optional[datetime] = None


class BookmarkCreateRequest(BaseSchema):
    question_id: int