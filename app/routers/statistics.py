"""Statistics router — HTTP concerns only.

Endpoints:
- GET /api/v1/statistics/dashboard (admin-only platform overview)
- GET /api/v1/statistics/category-distribution (question count per category)
- GET /api/v1/statistics/user-stats (per-user learning statistics)
"""

from fastapi import APIRouter, Depends, status

from app.dependencies import get_admin_user, get_current_user, get_db
from app.models.user import User
from app.schemas.statistics import (
    CategoryDistributionItem,
    DashboardStats,
    UserStats,
)
from app.services import statistics_service

router = APIRouter(prefix="/statistics", tags=["statistics"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/dashboard", status_code=status.HTTP_200_OK)
def get_dashboard(
    db=Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    result = statistics_service.get_dashboard_stats(db)
    return _envelope(DashboardStats.model_validate(result))


@router.get("/category-distribution", status_code=status.HTTP_200_OK)
def get_category_distribution(
    db=Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = statistics_service.get_category_distribution(db)
    return _envelope(
        [CategoryDistributionItem.model_validate(item) for item in result]
    )


@router.get("/user-stats", status_code=status.HTTP_200_OK)
def get_user_stats(
    db=Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = statistics_service.get_user_stats(db, current_user.id)
    return _envelope(UserStats.model_validate(result))
