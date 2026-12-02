"""Bookmark service."""

from app.exceptions import QuestionNotFound, ValidationError
from app.models.question import Question
from app.models.bookmark import Bookmark
from app.repositories.bookmark_repository import BookmarkRepository
from app.repositories.question_repository import QuestionRepository
from app.schemas.bookmark import BookmarkOut


def add_bookmark(db, user_id: int, question_id: int) -> BookmarkOut:
    """Bookmark a question for a user."""
    question = QuestionRepository.get_by_id(db, question_id)
    if question is None:
        raise QuestionNotFound()

    existing = BookmarkRepository.get_by_user_and_question(db, user_id, question_id)
    if existing:
        raise ValidationError("Question is already bookmarked.")

    bookmark = Bookmark(user_id=user_id, question_id=question_id)
    BookmarkRepository.create(db, bookmark)
    db.commit()
    db.refresh(bookmark)
    return BookmarkOut.model_validate(bookmark)


def remove_bookmark(db, user_id: int, question_id: int) -> None:
    """Remove a bookmark."""
    bookmark = BookmarkRepository.get_by_user_and_question(db, user_id, question_id)
    if bookmark is None:
        raise QuestionNotFound()
    BookmarkRepository.delete(db, bookmark)
    db.commit()


def list_bookmarks(db, user_id: int, page: int, page_size: int):
    items, total = BookmarkRepository.list_by_user(
        db, user_id=user_id, page=page, page_size=page_size
    )
    return [BookmarkOut.model_validate(b) for b in items], total