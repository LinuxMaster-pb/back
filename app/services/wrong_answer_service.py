"""Wrong answer service."""

from app.exceptions import QuestionNotFound
from app.repositories.wrong_answer_repository import WrongAnswerRepository
from app.schemas.wrong_answer import WrongAnswerOut


def list_wrong_answers(
    db, user_id: int, page: int, page_size: int, resolved: bool | None
):
    items, total = WrongAnswerRepository.list_by_user(
        db, user_id=user_id, page=page, page_size=page_size, resolved=resolved
    )
    return [WrongAnswerOut.model_validate(w) for w in items], total


def resolve_wrong_answer(db, user_id: int, wrong_answer_id: int) -> WrongAnswerOut:
    """Mark a wrong answer as resolved."""
    wrong = WrongAnswerRepository.get_by_id(db, wrong_answer_id)
    if wrong is None:
        raise QuestionNotFound()
    if wrong.user_id != user_id:
        raise QuestionNotFound()  # IDOR prevention

    wrong.resolved = True
    WrongAnswerRepository.update(db, wrong)
    db.commit()
    db.refresh(wrong)
    return WrongAnswerOut.model_validate(wrong)