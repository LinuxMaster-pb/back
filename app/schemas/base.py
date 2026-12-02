"""Shared Pydantic schema infrastructure.

- camelCase JSON output via an alias generator (snake_case -> camelCase).
- UTC ISO-8601 datetime serialization with trailing ``Z``.
- Standard response envelopes: success `{success, data}` and error
  `{success, error{code, message, details}}`.
- Consistent pagination block used by every list endpoint.
"""

from datetime import datetime, timezone
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


def to_camel_first(string: str) -> str:
    """Convert snake_case to camelCase but leave leading underscores alone."""
    return to_camel(string)


class BaseSchema(BaseModel):
    """Base schema: camelCase aliases, UTC ISO-8601 datetimes, strict validation."""

    model_config = ConfigDict(
        alias_generator=to_camel_first,
        populate_by_name=True,
        from_attributes=True,
        json_encoders={
            datetime: lambda dt: dt.astimezone(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),
        },
    )


# ---------------------------------------------------------------------------
# Response envelopes
# ---------------------------------------------------------------------------
T = TypeVar("T")


class SuccessResponse(BaseSchema, Generic[T]):
    data: T


class ErrorDetail(BaseSchema):
    code: str
    message: str
    details: Optional[dict] = None


class ErrorResponse(BaseSchema):
    success: bool = False
    error: ErrorDetail


class Pagination(BaseSchema):
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class ListResponse(BaseSchema, Generic[T]):
    items: list[T]
    pagination: Pagination


def paginate(items: list[Any], page: int, page_size: int, total_items: int) -> dict:
    """Build a standardized pagination dict."""
    total_pages = max(0, -(-total_items // page_size)) if page_size > 0 else 0
    return {
        "page": page,
        "pageSize": page_size,
        "totalItems": total_items,
        "totalPages": total_pages,
        "hasNext": page < total_pages,
        "hasPrevious": page > 1,
    }
