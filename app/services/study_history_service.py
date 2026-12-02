"""Study history service."""

from app.exceptions import QuestionNotFound
from app.repositories.study_history_repository import StudyHistoryRepository
from app.schemas.study_history import StudyHistoryOut


def list_study_history(
    db, user_id: int, page: int, page_size: int, mode: str | None
):
    items, total = StudyHistoryRepository.list_by_user(
        db, user_id=user_id, page=page, page_size=page_size, mode=mode
    )
    return [StudyHistoryOut.model_validate(h) for h in items], total


def get_study_history_item(db, user_id: int, history_id: int) -> StudyHistoryOut:
    history = StudyHistoryRepository.get_by_id(db, history_id)
    if history is None:
        raise QuestionNotFound()
    if history.user_id != user_id:
        raise QuestionNotFound()  # IDOR prevention
    return StudyHistoryOut.model_validate(history)