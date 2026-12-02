from typing import Literal
from pydantic import BaseModel, Field


class Pagination(BaseModel):
    page: int = Field(serialization_alias="page")
    limit: int = Field(serialization_alias="limit")
    total: int
    total_pages: int = Field(serialization_alias="totalPages")

    model_config = {"populate_by_name": True}


class Envelope(BaseModel):
    """Response envelope for all API endpoints."""
    success: Literal[True] = True
    data: dict

    model_config = {"populate_by_name": True}


class SimpleEnvelope(BaseModel):
    """Simple envelope for quiz endpoints."""
    success: Literal[True] = True
    data: dict

    model_config = {"populate_by_name": True}


class ListEnvelope(BaseModel):
    """List response envelope with pagination."""
    success: Literal[True] = True
    data: list
    pagination: Pagination

    model_config = {"populate_by_name": True}
