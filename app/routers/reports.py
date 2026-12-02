"""Report router — HTTP concerns only.

Endpoints:
- POST /api/v1/reports (create a report)
- GET /api/v1/reports (admin - list reports)
- PATCH /api/v1/reports/{reportId} (admin - update report)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_current_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.report import (
    ReportCreateRequest,
    ReportOut,
    ReportUpdateRequest,
)
from app.services import report_service

router = APIRouter(prefix="/reports", tags=["reports"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = report_service.create_report(db, current_user.id, payload)
    return _envelope(ReportOut.model_validate(result))


@router.get("/", status_code=status.HTTP_200_OK)
def list_reports(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    status: str | None = Query(None, alias="status"),
):
    items, total = report_service.list_reports(db, page, page_size, status)
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.patch("/{report_id}", status_code=status.HTTP_200_OK)
def update_report(
    report_id: int,
    payload: ReportUpdateRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    result = report_service.update_report(db, report_id, payload, current_user.id)
    return _envelope(ReportOut.model_validate(result))