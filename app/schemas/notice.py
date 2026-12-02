"""Notice request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class NoticeOut(BaseSchema):
    id: int
    title: str
    content: str
    is_published: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class NoticeCreateRequest(BaseSchema):
    title: str
    content: str
    is_published: bool = True


class NoticeUpdateRequest(BaseSchema):
    title: Optional[str] = None
    content: Optional[str] = None
    is_published: Optional[bool] = None