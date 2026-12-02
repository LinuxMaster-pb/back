"""Admin log request/response schemas."""

from datetime import datetime
from typing import Optional

from app.schemas.base import BaseSchema


class AdminLogOut(BaseSchema):
    id: int
    admin_id: int
    action: str
    target_resource: str
    target_id: Optional[str] = None
    log_metadata: Optional[str] = None
    created_at: Optional[datetime] = None