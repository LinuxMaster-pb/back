"""Report request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class ReportOut(BaseSchema):
    id: int
    question_id: int
    reason: str
    description: Optional[str] = None
    status: str
    admin_comment: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ReportCreateRequest(BaseSchema):
    question_id: int
    reason: str
    description: Optional[str] = None


class ReportUpdateRequest(BaseSchema):
    status: Optional[str] = None
    admin_comment: Optional[str] = None