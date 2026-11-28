from sqlalchemy.orm import Session
from app.models.category import Category
from app.repositories.base import Repository


class CategoryRepository(Repository[Category]):
    def get(self, db: Session, id: int) -> Category | None:
        return db.query(Category).filter(Category.id == id).first()

    def get_by_name(self, db: Session, name: str) -> Category | None:
        return db.query(Category).filter(Category.name == name).first()

    def list(
        self, db: Session, page: int, limit: int
    ) -> tuple[list[Category], int]:
        query = db.query(Category).order_by(Category.id.asc())
        total = query.count()
        items = query.offset((page - 1) * limit).limit(limit).all()
        return items, total

    def create(self, db: Session, category: Category) -> Category:
        db.add(category)
        db.flush()
        return category

    def delete(self, db: Session, category: Category) -> None:
        db.delete(category)

    def count_questions(self, db: Session, category_id: int) -> int:
        from app.models.question import Question
        from sqlalchemy import select
        result = db.execute(
            select(Question).filter(Question.category_id == category_id)
        )
        return len(result.scalars().all())