"""Question repository."""

import json
from typing import Optional

from sqlalchemy.orm import Session

from app.models.question import Question


class QuestionRepository:
    @staticmethod
    def get_by_id(db: Session, question_id: int) -> Question | None:
        return db.query(Question).filter(Question.id == question_id).first()

    @staticmethod
    def create(db: Session, question: Question) -> Question:
        db.add(question)
        db.flush()
        return question

    @staticmethod
    def update(db: Session, question: Question) -> Question:
        db.add(question)
        db.flush()
        return question

    @staticmethod
    def delete(db: Session, question: Question) -> None:
        db.delete(question)
        db.flush()

    @staticmethod
    def list_questions(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        category_id: Optional[int] = None,
        search: Optional[str] = None,
        difficulty: Optional[str] = None,
        status: Optional[str] = None,
        admin: bool = False,
        sort_by: str = "id",
        sort_order: str = "asc",
    ) -> tuple[list[Question], int]:
        query = db.query(Question)

        # Visibility: non-admins only see published questions
        if not admin:
            query = query.filter(Question.status == "PUBLISHED")

        if category_id is not None:
            query = query.filter(Question.category_id == category_id)
        if search:
            like = f"%{search}%"
            query = query.filter(Question.content.ilike(like))
        if difficulty:
            query = query.filter(Question.difficulty == difficulty)
        if status:
            query = query.filter(Question.status == status)

        # Apply sorting
        order_column = getattr(Question, sort_by, Question.id)
        if sort_order == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())

        total = query.count()
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()
        return items, total
