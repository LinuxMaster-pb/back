"""Study history repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.study_history import StudyHistory


class StudyHistoryRepository:
    @staticmethod
    def get_by_id(db: Session, history_id: int) -> StudyHistory | None:
        return (
            db.query(StudyHistory).filter(StudyHistory.id == history_id).first()
        )

    @staticmethod
    def list_by_user(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        mode: Optional[str] = None,
    ) -> tuple[list[StudyHistory], int]:
        query = db.query(StudyHistory).filter(StudyHistory.user_id == user_id)
        if mode:
            query = query.filter(StudyHistory.mode == mode)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(StudyHistory.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, history: StudyHistory) -> StudyHistory:
        db.add(history)
        db.flush()
        return history

    @staticmethod
    def delete(db: Session, history: StudyHistory) -> None:
        db.delete(history)
        db.flush()