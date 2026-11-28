from sqlalchemy.orm import Session
from app.models.question import Question


class QuestionRepository:
    def get(self, db: Session, id: int) -> Question | None:
        return db.query(Question).filter(Question.id == id).first()

    def create(self, db: Session, question: Question) -> Question:
        db.add(question)
        db.flush()
        return question

    def count_questions(self, db: Session, category_id: int) -> int:
        from sqlalchemy import select
        result = db.execute(select(Question).filter(Question.category_id == category_id))
        return len(result.scalars().all())

    def delete(self, db: Session, question: Question) -> None:
        db.delete(question)
        db.flush()
