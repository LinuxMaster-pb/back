"""Exam repository."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.exam import Exam
from app.models.exam_answer import ExamAnswer
from app.models.exam_question import ExamQuestion


class ExamRepository:
    @staticmethod
    def get_by_id(db: Session, exam_id: int) -> Exam | None:
        return db.query(Exam).filter(Exam.id == exam_id).first()

    @staticmethod
    def get_by_id_with_questions(db: Session, exam_id: int) -> Exam | None:
        return (
            db.query(Exam)
            .filter(Exam.id == exam_id)
            .first()
        )

    @staticmethod
    def create(db: Session, exam: Exam) -> Exam:
        db.add(exam)
        db.flush()
        return exam

    @staticmethod
    def update(db: Session, exam: Exam) -> Exam:
        db.add(exam)
        db.flush()
        return exam

    @staticmethod
    def delete(db: Session, exam: Exam) -> None:
        db.delete(exam)
        db.flush()

    @staticmethod
    def list_exams(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        mode: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Exam], int]:
        query = db.query(Exam).filter(Exam.user_id == user_id)
        if mode:
            query = query.filter(Exam.mode == mode)
        if status:
            query = query.filter(Exam.status == status)

        total = query.count()
        offset = (page - 1) * page_size
        items = query.order_by(Exam.created_at.desc()).offset(offset).limit(page_size).all()
        return items, total

    @staticmethod
    def get_active_exam(db: Session, user_id: int) -> Exam | None:
        """Get the user's current in-progress exam, if any."""
        now = datetime.now(timezone.utc)
        return (
            db.query(Exam)
            .filter(
                Exam.user_id == user_id,
                Exam.status == "IN_PROGRESS",
                Exam.expires_at > now,
            )
            .first()
        )

    @staticmethod
    def count_in_progress(db: Session, user_id: int) -> int:
        return (
            db.query(Exam)
            .filter(Exam.user_id == user_id, Exam.status == "IN_PROGRESS")
            .count()
        )


class ExamQuestionRepository:
    @staticmethod
    def get_by_id(db: Session, exam_question_id: int) -> ExamQuestion | None:
        return (
            db.query(ExamQuestion)
            .filter(ExamQuestion.id == exam_question_id)
            .first()
        )

    @staticmethod
    def list_by_exam(db: Session, exam_id: int) -> list[ExamQuestion]:
        return (
            db.query(ExamQuestion)
            .filter(ExamQuestion.exam_id == exam_id)
            .order_by(ExamQuestion.position.asc())
            .all()
        )

    @staticmethod
    def create(db: Session, exam_question: ExamQuestion) -> ExamQuestion:
        db.add(exam_question)
        db.flush()
        return exam_question

    @staticmethod
    def delete_by_exam(db: Session, exam_id: int) -> None:
        db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).delete()
        db.flush()


class ExamAnswerRepository:
    @staticmethod
    def get_by_id(db: Session, exam_answer_id: int) -> ExamAnswer | None:
        return (
            db.query(ExamAnswer)
            .filter(ExamAnswer.id == exam_answer_id)
            .first()
        )

    @staticmethod
    def get_by_exam_and_question(
        db: Session, exam_id: int, question_id: int
    ) -> ExamAnswer | None:
        return (
            db.query(ExamAnswer)
            .filter(
                ExamAnswer.exam_id == exam_id,
                ExamAnswer.question_id == question_id,
            )
            .first()
        )

    @staticmethod
    def list_by_exam(db: Session, exam_id: int) -> list[ExamAnswer]:
        return (
            db.query(ExamAnswer)
            .filter(ExamAnswer.exam_id == exam_id)
            .all()
        )

    @staticmethod
    def create(db: Session, exam_answer: ExamAnswer) -> ExamAnswer:
        db.add(exam_answer)
        db.flush()
        return exam_answer

    @staticmethod
    def update(db: Session, exam_answer: ExamAnswer) -> ExamAnswer:
        db.add(exam_answer)
        db.flush()
        return exam_answer

    @staticmethod
    def delete_by_exam(db: Session, exam_id: int) -> None:
        db.query(ExamAnswer).filter(ExamAnswer.exam_id == exam_id).delete()
        db.flush()