from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.config import Settings
from app.database.connection import get_db
from app.repositories.categories import CategoryRepository
from app.services.categories import CategoryService
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.schemas.envelope import Envelope, ListEnvelope


router = APIRouter(tags=["categories"])


def get_category_service(
    db=Depends(get_db), settings: Settings = Depends(get_settings)
) -> CategoryService:
    return CategoryService(db, settings)


@router.post(
    "/categories",
    status_code=201,
    response_model=Envelope,
    summary="Create category",
    description="Create a new category",
)
async def create_category(
    payload: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
) -> Envelope:
    cat = service.create(payload)
    return Envelope(data=CategoryResponse.model_validate(cat).model_dump())


@router.get(
    "/categories",
    response_model=ListEnvelope,
    summary="List categories",
    description="List all categories with pagination",
)
async def list_categories(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    service: CategoryService = Depends(get_category_service),
) -> ListEnvelope:
    items, total = service.list(page=page, limit=limit)
    total_pages = (total + limit - 1) // limit if total > 0 else 0
    pagination = {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
    }
    response_items = [CategoryResponse.model_validate(c) for c in items]
    return ListEnvelope(data=response_items, pagination=pagination)


@router.get(
    "/categories/{category_id}",
    response_model=Envelope,
    summary="Get category",
    description="Get a category by ID",
)
async def get_category(
    category_id: int,
    service: CategoryService = Depends(get_category_service),
) -> Envelope:
    cat = service.get(category_id)
    return Envelope(data=CategoryResponse.model_validate(cat).model_dump())


@router.patch(
    "/categories/{category_id}",
    response_model=Envelope,
    summary="Update category",
    description="Update a category by ID",
)
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
) -> Envelope:
    cat = service.update(category_id, payload)
    return Envelope(data=CategoryResponse.model_validate(cat).model_dump())


@router.delete(
    "/categories/{category_id}",
    response_model=Envelope,
    summary="Delete category",
    description="Delete a category by ID",
)
async def delete_category(
    category_id: int,
    service: CategoryService = Depends(get_category_service),
) -> Envelope:
    return Envelope(data=service.delete(category_id))
