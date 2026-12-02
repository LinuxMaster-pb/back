"""Category request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class CategoryOut(BaseSchema):
    id: int
    name: str
    description: Optional[str] = None


class CategoryCreateRequest(BaseSchema):
    name: str
