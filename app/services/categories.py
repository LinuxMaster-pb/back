from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from math import ceil

from app.repositories.categories import CategoryRepository
from app.core.config import Settings
from app.core.exceptions import AppError, ConflictError, NotFoundError, BadRequestError
from app.models.category import Category
from app.repositories.questions import QuestionRepository


class CategoryService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.repo = CategoryRepository()

    # --- Create ---
    def create(self, payload) -> Category:
        # Duplicate name check
        existing = self.repo.get_by_name(self.db, payload.name)
        if existing:
            raise ConflictError("CATEGORY_NAME_DUPLICATE")
        category = Category(name=payload.name)
        self.repo.create(self.db, category)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("CATEGORY_NAME_DUPLICATE")
        return category

    # --- Get ---
    def get(self, category_id: int) -> Category:
        category = self.repo.get(self.db, category_id)
        if not category:
            raise NotFoundError("CATEGORY_NOT_FOUND")
        return category

    # --- List ---
    def list(self, page: int, limit: int) -> tuple[list, int]:
        items, total = self.repo.list(self.db, page=page, limit=limit)
        return items, total

    # --- Update ---
    def update(self, category_id: int, payload) -> Category:
        category = self.repo.get(self.db, category_id)
        if not category:
            raise NotFoundError("CATEGORY_NOT_FOUND")
        # Merge payload onto stored row (only provided fields)
        payload_dict = payload.model_dump(exclude_unset=True)
        if not payload_dict:
            raise BadRequestError("EMPTY_UPDATE")
        # Apply changes
        for key, value in payload_dict.items():
            setattr(category, key, value)
        # Duplicate check excluding self
        existing = self.repo.get_by_name(self.db, category.name)
        if existing and existing.id != category_id:
            raise ConflictError("CATEGORY_NAME_DUPLICATE")
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("CATEGORY_NAME_DUPLICATE")
        return category

    # --- Delete ---
    def delete(self, category_id: int) -> dict:
        category = self.repo.get(self.db, category_id)
        if not category:
            raise NotFoundError("CATEGORY_NOT_FOUND")
        q_repo = QuestionRepository()
        count = q_repo.count_questions(self.db, category_id)
        if count > 0:
            raise ConflictError("CATEGORY_IN_USE")
        self.repo.delete(self.db, category)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("CATEGORY_IN_USE")
        return {"id": category.id}
