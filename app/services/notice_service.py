"""Notice service."""

from app.exceptions import QuestionNotFound
from app.repositories.notice_repository import NoticeRepository
from app.schemas.notice import NoticeOut


def list_notices(
    db, page: int, page_size: int, published_only: bool
):
    items, total = NoticeRepository.list_notices(
        db, page=page, page_size=page_size, published_only=published_only
    )
    return [NoticeOut.model_validate(n) for n in items], total


def get_notice(db, notice_id: int) -> NoticeOut:
    notice = NoticeRepository.get_by_id(db, notice_id)
    if notice is None:
        raise QuestionNotFound()
    return NoticeOut.model_validate(notice)


def create_notice(db, payload, admin_user_id: int) -> NoticeOut:
    from app.models.notice import Notice

    notice = Notice(
        title=payload.title,
        content=payload.content,
        is_published=payload.is_published,
    )
    NoticeRepository.create(db, notice)
    db.commit()
    db.refresh(notice)
    return NoticeOut.model_validate(notice)


def update_notice(db, notice_id: int, payload, admin_user_id: int) -> NoticeOut:
    notice = NoticeRepository.get_by_id(db, notice_id)
    if notice is None:
        raise QuestionNotFound()

    if payload.title is not None:
        notice.title = payload.title
    if payload.content is not None:
        notice.content = payload.content
    if payload.is_published is not None:
        notice.is_published = payload.is_published

    NoticeRepository.update(db, notice)
    db.commit()
    db.refresh(notice)
    return NoticeOut.model_validate(notice)


def delete_notice(db, notice_id: int, admin_user_id: int) -> None:
    notice = NoticeRepository.get_by_id(db, notice_id)
    if notice is None:
        raise QuestionNotFound()
    NoticeRepository.delete(db, notice)
    db.commit()