"""Category service — business rules for category management."""

from app.exceptions import (
    CategoryAlreadyExists,
    CategoryInUse,
    CategoryNameAlreadyExists,
    CategoryNotFound,
)
from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryOut


def list_categories(db, page, page_size, search, sort_by, sort_order):
    items, total = CategoryRepository.list_categories(
        db, page, page_size, search, sort_by, sort_order
    )
    return [CategoryOut.model_validate(c) for c in items], total


def get_category(db, category_id: int) -> CategoryOut:
    category = CategoryRepository.get_by_id(db, category_id)
    if category is None:
        raise CategoryNotFound()
    return CategoryOut.model_validate(category)


def create_category(db, name: str) -> CategoryOut:
    if CategoryRepository.get_by_name(db, name):
        raise CategoryAlreadyExists()
    category = Category(name=name)
    CategoryRepository.create(db, category)
    db.commit()
    db.refresh(category)
    return CategoryOut.model_validate(category)


def update_category(db, category_id: int, name: str) -> CategoryOut:
    category = CategoryRepository.get_by_id(db, category_id)
    if category is None:
        raise CategoryNotFound()

    existing = CategoryRepository.get_by_name(db, name)
    if existing and existing.id != category_id:
        raise CategoryNameAlreadyExists()

    category.name = name
    CategoryRepository.update(db, category)
    db.commit()
    db.refresh(category)
    return CategoryOut.model_validate(category)


def delete_category(db, category_id: int) -> None:
    category = CategoryRepository.get_by_id(db, category_id)
    if category is None:
        raise CategoryNotFound()

    if CategoryRepository.count_questions(db, category_id) > 0:
        raise CategoryInUse()

    CategoryRepository.delete(db, category)
    db.commit()
