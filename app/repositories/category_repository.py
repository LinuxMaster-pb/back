"""Category repository."""

from sqlalchemy.orm import Session

from app.models.category import Category


class CategoryRepository:
    @staticmethod
    def get_by_id(db: Session, category_id: int) -> Category | None:
        return db.query(Category).filter(Category.id == category_id).first()

    @staticmethod
    def get_by_name(db: Session, name: str) -> Category | None:
        return db.query(Category).filter(Category.name == name).first()

    @staticmethod
    def create(db: Session, category: Category) -> Category:
        db.add(category)
        db.flush()
        return category

    @staticmethod
    def update(db: Session, category: Category) -> Category:
        db.add(category)
        db.flush()
        return category

    @staticmethod
    def delete(db: Session, category: Category) -> None:
        db.delete(category)
        db.flush()

    @staticmethod
    def list_categories(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        sort_by: str = "name",
        sort_order: str = "asc",
    ) -> tuple[list[Category], int]:
        query = db.query(Category)
        if search:
            like = f"%{search}%"
            query = query.filter(Category.name.ilike(like))

        # Apply sorting
        order_column = getattr(Category, sort_by, Category.name)
        if sort_order == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())

        total = query.count()
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()
        return items, total

    @staticmethod
    def count_questions(db: Session, category_id: int) -> int:
        from app.models.question import Question

        return (
            db.query(Question)
            .filter(Question.category_id == category_id)
            .count()
        )
