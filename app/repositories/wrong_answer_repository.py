"""Wrong answer repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.wrong_answer import WrongAnswer


class WrongAnswerRepository:
    @staticmethod
    def get_by_id(db: Session, wrong_answer_id: int) -> WrongAnswer | None:
        return (
            db.query(WrongAnswer).filter(WrongAnswer.id == wrong_answer_id).first()
        )

    @staticmethod
    def get_by_user_and_question(
        db: Session, user_id: int, question_id: int
    ) -> WrongAnswer | None:
        return (
            db.query(WrongAnswer)
            .filter(
                WrongAnswer.user_id == user_id,
                WrongAnswer.question_id == question_id,
            )
            .first()
        )

    @staticmethod
    def list_by_user(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        resolved: Optional[bool] = None,
    ) -> tuple[list[WrongAnswer], int]:
        query = db.query(WrongAnswer).filter(WrongAnswer.user_id == user_id)
        if resolved is not None:
            query = query.filter(WrongAnswer.resolved == resolved)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(WrongAnswer.last_incorrect_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, wrong_answer: WrongAnswer) -> WrongAnswer:
        db.add(wrong_answer)
        db.flush()
        return wrong_answer

    @staticmethod
    def update(db: Session, wrong_answer: WrongAnswer) -> WrongAnswer:
        db.add(wrong_answer)
        db.flush()
        return wrong_answer

    @staticmethod
    def delete(db: Session, wrong_answer: WrongAnswer) -> None:
        db.delete(wrong_answer)
        db.flush()