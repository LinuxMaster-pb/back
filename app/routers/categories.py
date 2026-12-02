"""Category router — HTTP concerns only.

Endpoints:
- GET /api/v1/categories (public)
- GET /api/v1/categories/{categoryId} (public)
- POST /api/v1/categories (admin)
- PATCH /api/v1/categories/{categoryId} (admin)
- DELETE /api/v1/categories/{categoryId} (admin)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_admin_user, get_db
from app.repositories.category_repository import CategoryRepository
from app.schemas.base import paginate
from app.schemas.category import CategoryCreateRequest, CategoryOut
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.get("/", status_code=status.HTTP_200_OK)
def list_categories(
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
    search: str | None = Query(None, alias="search"),
    sort_by: str = Query("name", alias="sortBy"),
    sort_order: str = Query("asc", alias="sortOrder"),
):
    items, total = category_service.list_categories(
        db, page, page_size, search, sort_by, sort_order
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.get("/{category_id}", status_code=status.HTTP_200_OK)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    return _envelope(category_service.get_category(db, category_id))


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    return _envelope(category_service.create_category(db, payload.name))


@router.patch("/{category_id}", status_code=status.HTTP_200_OK)
def update_category(
    category_id: int,
    payload: CategoryCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    return _envelope(
        category_service.update_category(db, category_id, payload.name)
    )


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    category_service.delete_category(db, category_id)
    return None
