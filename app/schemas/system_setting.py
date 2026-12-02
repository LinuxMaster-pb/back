"""System setting request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class SystemSettingOut(BaseSchema):
    id: int
    key: str
    value: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class SystemSettingUpdateRequest(BaseSchema):
    key: str
    value: str