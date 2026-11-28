from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.config import Settings
from app.database.connection import get_db
from app.schemas.envelope import Envelope


router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=Envelope,
    summary="Health check",
    description="Check API health status",
)
async def health() -> Envelope:
    return Envelope(data={"status": "ok"})
