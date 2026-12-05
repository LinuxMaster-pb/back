"""Statistics repository — read-only aggregation queries.

Repositories own queries only; no commits, no HTTP logic.
"""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.exam_result import ExamResult
from app.models.question import Question
from app.models.study_history import StudyHistory
from app.models.user import User


class StatisticsRepository:
    @staticmethod
    def get_dashboard_stats(db: Session) -> dict:
        total_questions = db.query(Question).count()
        published_questions = (
            db.query(Question)
            .filter(Question.status == "PUBLISHED")
            .count()
        )
        total_users = db.query(User).count()
        total_exam_attempts = db.query(ExamResult).count()
        avg_score = (
            db.query(func.avg(ExamResult.score))
            .scalar()
        )
        average_score = round(float(avg_score), 2) if avg_score is not None else 0.0

        return {
            "total_questions": total_questions,
            "published_questions": published_questions,
            "total_users": total_users,
            "total_exam_attempts": total_exam_attempts,
            "average_score": average_score,
        }

    @staticmethod
    def get_category_distribution(db: Session) -> list[dict]:
        rows = (
            db.query(
                Category.id,
                Category.name,
                func.count(Question.id).label("question_count"),
            )
            .outerjoin(Question, Question.category_id == Category.id)
            .group_by(Category.id, Category.name)
            .order_by(Category.id)
            .all()
        )
        return [
            {
                "category_id": row.id,
                "category_name": row.name,
                "question_count": row.question_count,
            }
            for row in rows
        ]

    @staticmethod
    def get_user_stats(db: Session, user_id: int) -> dict:
        rows = (
            db.query(
                func.count(StudyHistory.id).label("total_exams_taken"),
                func.avg(StudyHistory.score).label("average_score"),
                func.max(StudyHistory.score).label("highest_score"),
                func.sum(StudyHistory.duration_minutes).label("total_study_minutes"),
            )
            .filter(StudyHistory.user_id == user_id)
            .one()
        )
        return {
            "total_exams_taken": rows.total_exams_taken or 0,
            "average_score": round(float(rows.average_score), 2) if rows.average_score is not None else 0.0,
            "highest_score": rows.highest_score or 0,
            "total_study_minutes": rows.total_study_minutes or 0,
        }
