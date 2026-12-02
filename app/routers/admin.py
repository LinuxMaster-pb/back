"""Administration router — HTTP concerns only.

Endpoints:
- GET /api/v1/admin/users (list users)
- GET /api/v1/admin/dashboard (dashboard statistics)
- GET /api/v1/admin/logs (admin audit logs)
- GET /api/v1/admin/settings (system settings)
- PATCH /api/v1/admin/settings/{key} (update system setting)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.admin_log import AdminLogOut
from app.schemas.base import paginate
from app.schemas.system_setting import SystemSettingOut, SystemSettingUpdateRequest
from app.services import admin_log_service
from app.services import system_setting_service

router = APIRouter(prefix="/admin", tags=["admin"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/users", status_code=status.HTTP_200_OK)
def list_admin_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    search: str | None = Query(None, alias="search"),
    role: str | None = Query(None, alias="role"),
):
    from app.schemas.user import UserOut

    items, total = UserRepository.list_users(
        db, page=page, page_size=page_size, search=search, role=role
    )
    return _envelope(
        {
            "items": [UserOut.model_validate(u) for u in items],
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/dashboard", status_code=status.HTTP_200_OK)
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    from app.models.category import Category
    from app.models.exam import Exam
    from app.models.question import Question
    from app.models.user import User

    total_users = db.query(User).count()
    total_questions = db.query(Question).count()
    total_categories = db.query(Category).count()
    total_exams = db.query(Exam).count()
    published_questions = (
        db.query(Question).filter(Question.status == "PUBLISHED").count()
    )

    return _envelope(
        {
            "totalUsers": total_users,
            "totalQuestions": total_questions,
            "totalCategories": total_categories,
            "totalExams": total_exams,
            "publishedQuestions": published_questions,
        }
    )


@router.get("/logs", status_code=status.HTTP_200_OK)
def admin_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    admin_id: int | None = Query(None, alias="adminId"),
    action: str | None = Query(None, alias="action"),
):
    items, total = admin_log_service.list_admin_logs(
        db, page, page_size, admin_id, action
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/settings", status_code=status.HTTP_200_OK)
def admin_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
):
    items, total = system_setting_service.list_system_settings(db, page, page_size)
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.patch("/settings/{key}", status_code=status.HTTP_200_OK)
def update_admin_setting(
    key: str,
    payload: SystemSettingUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    result = system_setting_service.update_system_setting(db, key, payload, current_user.id)
    return _envelope(SystemSettingOut.model_validate(result))