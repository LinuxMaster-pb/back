"""Bookmark repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.bookmark import Bookmark


class BookmarkRepository:
    @staticmethod
    def get_by_id(db: Session, bookmark_id: int) -> Bookmark | None:
        return db.query(Bookmark).filter(Bookmark.id == bookmark_id).first()

    @staticmethod
    def get_by_user_and_question(
        db: Session, user_id: int, question_id: int
    ) -> Bookmark | None:
        return (
            db.query(Bookmark)
            .filter(
                Bookmark.user_id == user_id,
                Bookmark.question_id == question_id,
            )
            .first()
        )

    @staticmethod
    def list_by_user(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Bookmark], int]:
        query = db.query(Bookmark).filter(Bookmark.user_id == user_id)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(Bookmark.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, bookmark: Bookmark) -> Bookmark:
        db.add(bookmark)
        db.flush()
        return bookmark

    @staticmethod
    def delete(db: Session, bookmark: Bookmark) -> None:
        db.delete(bookmark)
        db.flush()