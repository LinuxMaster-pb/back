"""Question service — business rules for question management."""

import json

from app.exceptions import CategoryNotFound, InvalidQuestion
from app.models.category import Category
from app.models.question import Question
from app.repositories.question_repository import QuestionRepository
from app.schemas.question import (
    ChoiceCreate,
    QuestionCreateRequest,
    QuestionOut,
    QuestionUpdateRequest,
)


def _choices_to_db(choices: list[ChoiceCreate]) -> str:
    return json.dumps([{"key": c.key, "text": c.text} for c in choices], ensure_ascii=False)


def _question_to_out(question: Question, include_answer: bool = False) -> QuestionOut:
    choices = json.loads(question.choices) if isinstance(question.choices, str) else question.choices
    data = {
        "id": question.id,
        "category_id": question.category_id,
        "content": question.content,
        "choices": [{"key": c["key"], "text": c["text"]} for c in choices],
        "difficulty": question.difficulty,
        "status": question.status,
        "created_at": question.created_at,
        "updated_at": question.updated_at,
    }
    if include_answer:
        data["answer"] = question.answer
        data["explanation"] = question.explanation
    return QuestionOut.model_validate(data)


def list_questions(
    db,
    page: int,
    page_size: int,
    category_id: int | None,
    search: str | None,
    difficulty: str | None,
    sort_by: str,
    sort_order: str,
    admin: bool = False,
):
    items, total = QuestionRepository.list_questions(
        db,
        page=page,
        page_size=page_size,
        category_id=category_id,
        search=search,
        difficulty=difficulty,
        status=None,
        admin=admin,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return [
        _question_to_out(q, include_answer=admin) for q in items
    ], total


def get_question(db, question_id: int, admin: bool = False) -> QuestionOut:
    question = QuestionRepository.get_by_id(db, question_id)
    if question is None:
        from app.exceptions import QuestionNotFound

        raise QuestionNotFound()

    # Non-admins cannot see draft/unpublished questions
    if not admin and question.status != "PUBLISHED":
        from app.exceptions import QuestionNotFound

        raise QuestionNotFound()

    return _question_to_out(question, include_answer=admin)


def create_question(db, payload: QuestionCreateRequest, admin: bool = False) -> QuestionOut:
    # Validate category exists
    category = db.query(Category).filter(Category.id == payload.category_id).first()
    if category is None:
        raise CategoryNotFound()

    # Validate choices have unique keys
    keys = [c.key for c in payload.choices]
    if len(keys) != len(set(keys)):
        raise InvalidQuestion("Choice keys must be unique.")

    question = Question(
        category_id=payload.category_id,
        content=payload.content,
        choices=_choices_to_db(payload.choices),
        answer=payload.answer,
        explanation=payload.explanation,
        difficulty=payload.difficulty,
        status=payload.status,
    )
    QuestionRepository.create(db, question)
    db.commit()
    db.refresh(question)
    return _question_to_out(question, include_answer=admin)


def update_question(db, question_id: int, payload: QuestionUpdateRequest, admin: bool = False) -> QuestionOut:
    question = QuestionRepository.get_by_id(db, question_id)
    if question is None:
        from app.exceptions import QuestionNotFound

        raise QuestionNotFound()

    if payload.category_id is not None:
        category = db.query(Category).filter(Category.id == payload.category_id).first()
        if category is None:
            raise CategoryNotFound()
        question.category_id = payload.category_id

    if payload.content is not None:
        question.content = payload.content
    if payload.choices is not None:
        keys = [c.key for c in payload.choices]
        if len(keys) != len(set(keys)):
            raise InvalidQuestion("Choice keys must be unique.")
        question.choices = _choices_to_db(payload.choices)
    if payload.answer is not None:
        question.answer = payload.answer
    if payload.explanation is not None:
        question.explanation = payload.explanation
    if payload.difficulty is not None:
        question.difficulty = payload.difficulty
    if payload.status is not None:
        question.status = payload.status

    QuestionRepository.update(db, question)
    db.commit()
    db.refresh(question)
    return _question_to_out(question, include_answer=admin)


def delete_question(db, question_id: int) -> None:
    question = QuestionRepository.get_by_id(db, question_id)
    if question is None:
        from app.exceptions import QuestionNotFound

        raise QuestionNotFound()

    QuestionRepository.delete(db, question)
    db.commit()


def update_question_status(db, question_id: int, status: str) -> QuestionOut:
    question = QuestionRepository.get_by_id(db, question_id)
    if question is None:
        from app.exceptions import QuestionNotFound

        raise QuestionNotFound()

    valid_statuses = {"DRAFT", "PUBLISHED", "ARCHIVED"}
    if status not in valid_statuses:
        from app.exceptions import ValidationError

        raise ValidationError(f"Invalid status. Must be one of {sorted(valid_statuses)}.")

    question.status = status
    QuestionRepository.update(db, question)
    db.commit()
    db.refresh(question)
    return _question_to_out(question, include_answer=True)
