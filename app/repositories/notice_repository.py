"""Notice repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.notice import Notice


class NoticeRepository:
    @staticmethod
    def get_by_id(db: Session, notice_id: int) -> Notice | None:
        return db.query(Notice).filter(Notice.id == notice_id).first()

    @staticmethod
    def list_notices(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        published_only: bool = False,
    ) -> tuple[list[Notice], int]:
        query = db.query(Notice)
        if published_only:
            query = query.filter(Notice.is_published == True)  # noqa: E712
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(Notice.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, notice: Notice) -> Notice:
        db.add(notice)
        db.flush()
        return notice

    @staticmethod
    def update(db: Session, notice: Notice) -> Notice:
        db.add(notice)
        db.flush()
        return notice

    @staticmethod
    def delete(db: Session, notice: Notice) -> None:
        db.delete(notice)
        db.flush()