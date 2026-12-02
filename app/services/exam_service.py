"""Examination service — business rules for exams."""

import json
from datetime import datetime, timedelta, timezone

from sqlalchemy import func

from app.config import settings
from app.exceptions import (
    ExamAlreadySubmitted,
    ExamExpired,
    InsufficientQuestions,
    InvalidQuestion,
    InvalidSelectedChoice,
    QuestionNotFound,
    QuestionNotInExam,
    ValidationError,
)
from app.models.exam import Exam
from app.models.exam_answer import ExamAnswer
from app.models.exam_question import ExamQuestion
from app.models.question import Question
from app.models.study_history import StudyHistory
from app.models.wrong_answer import WrongAnswer
from app.repositories.exam_repository import (
    ExamAnswerRepository,
    ExamQuestionRepository,
    ExamRepository,
)
from app.repositories.question_repository import QuestionRepository
from app.repositories.study_history_repository import StudyHistoryRepository
from app.repositories.wrong_answer_repository import WrongAnswerRepository
from app.schemas.exam import (
    ExamChoiceOut,
    ExamCreateRequest,
    ExamDetailOut,
    ExamOut,
    ExamQuestionOut,
    ExamResultOut,
    ExamSaveAnswerRequest,
)
from app.services import question_service as qs


def _question_out(q, include_answer: bool = False) -> dict:
    choices = json.loads(q.choices) if isinstance(q.choices, str) else q.choices
    data = {
        "id": q.id,
        "category_id": q.category_id,
        "content": q.content,
        "choices": [{"key": c["key"], "text": c["text"]} for c in choices],
        "difficulty": q.difficulty,
        "status": q.status,
        "created_at": q.created_at,
        "updated_at": q.updated_at,
    }
    if include_answer:
        data["answer"] = q.answer
        data["explanation"] = q.explanation
    return data


def _exam_question_out(
    eq: ExamQuestion, include_correct: bool = False
) -> ExamQuestionOut:
    choices = json.loads(eq.choices) if isinstance(eq.choices, str) else eq.choices
    return ExamQuestionOut(
        id=eq.id,
        position=eq.position,
        content=eq.content,
        choices=[ExamChoiceOut(key=c["key"], text=c["text"]) for c in choices],
        correct_answer=eq.correct_answer if include_correct else None,
        explanation=eq.explanation if include_correct else None,
    )


def create_exam(db, user_id: int, payload: ExamCreateRequest) -> ExamOut:
    """Create a new examination with a fixed snapshot of questions."""
    mode = payload.mode.upper()
    if mode not in ("PRACTICE", "MOCK"):
        raise ValidationError('mode must be "PRACTICE" or "MOCK".')

    # Only one in-progress exam per user at a time
    existing = ExamRepository.get_active_exam(db, user_id)
    if existing:
        raise ValidationError("An in-progress examination already exists.")

    # Build query for eligible questions (published only)
    query = db.query(Question).filter(Question.status == "PUBLISHED")
    if payload.category_id:
        query = query.filter(Question.category_id == payload.category_id)
    if payload.difficulty:
        query = query.filter(Question.difficulty == payload.difficulty)

    total_available = query.count()
    if total_available < payload.question_count:
        raise InsufficientQuestions()

    # Select questions deterministically (ordered by id for portability across SQLite/MySQL)
    questions = query.order_by(Question.id.asc()).limit(payload.question_count).all()

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=60)  # 1-hour exam window

    exam = Exam(
        user_id=user_id,
        mode=mode,
        status="IN_PROGRESS",
        total_questions=len(questions),
        started_at=now,
        expires_at=expires_at,
    )
    ExamRepository.create(db, exam)
    db.flush()  # get exam.id

    # Create question snapshots
    for idx, q in enumerate(questions):
        snapshot = ExamQuestion(
            exam_id=exam.id,
            question_id=q.id,
            position=idx + 1,
            content=q.content,
            choices=q.choices,
            correct_answer=q.answer,
            explanation=q.explanation,
        )
        ExamQuestionRepository.create(db, snapshot)

    db.commit()
    db.refresh(exam)
    return ExamOut.model_validate(exam)


def list_exams(
    db, user_id: int, page: int, page_size: int, mode: str | None, status: str | None
):
    items, total = ExamRepository.list_exams(
        db, user_id=user_id, page=page, page_size=page_size, mode=mode, status=status
    )
    return [ExamOut.model_validate(e) for e in items], total


def get_exam_detail(db, exam_id: int, user_id: int) -> ExamDetailOut:
    """Get exam details including questions (answers withheld for MOCK)."""
    exam = ExamRepository.get_by_id(db, exam_id)
    if exam is None:
        raise QuestionNotFound()  # reuse: not found
    if exam.user_id != user_id:
        raise QuestionNotFound()  # IDOR prevention: never reveal existence

    questions = ExamQuestionRepository.list_by_exam(db, exam_id)

    # For MOCK mode, withhold correct answers and explanations during the exam
    include_correct = (
        exam.mode == "PRACTICE" or exam.status == "SUBMITTED"
    )

    return ExamDetailOut(
        id=exam.id,
        mode=exam.mode,
        status=exam.status,
        total_questions=exam.total_questions,
        answered_questions=exam.answered_questions,
        correct_answers=exam.correct_answers,
        incorrect_answers=exam.incorrect_answers,
        unanswered_questions=exam.unanswered_questions,
        score=exam.score,
        started_at=exam.started_at,
        expires_at=exam.expires_at,
        submitted_at=exam.submitted_at,
        created_at=exam.created_at,
        questions=[
            _exam_question_out(eq, include_correct=include_correct) for eq in questions
        ],
    )


def save_answer(db, exam_id: int, user_id: int, payload: ExamSaveAnswerRequest):
    """Save or update a user's answer for a question in an exam."""
    exam = ExamRepository.get_by_id(db, exam_id)
    if exam is None:
        raise QuestionNotFound()
    if exam.user_id != user_id:
        raise QuestionNotFound()  # IDOR prevention
    if exam.status != "IN_PROGRESS":
        raise ExamAlreadySubmitted()

    now = datetime.now(timezone.utc)
    if now > exam.expires_at:
        exam.status = "EXPIRED"
        ExamRepository.update(db, exam)
        db.commit()
        raise ExamExpired()

    # Verify the question is part of this exam
    eq = None
    for candidate in ExamQuestionRepository.list_by_exam(db, exam_id):
        if candidate.question_id == payload.question_id:
            eq = candidate
            break
    if eq is None:
        raise QuestionNotInExam()

    # Upsert the answer
    existing = ExamAnswerRepository.get_by_exam_and_question(
        db, exam_id, payload.question_id
    )
    if existing:
        existing.selected_choice = payload.selected_choice
        existing.updated_at = now
        ExamAnswerRepository.update(db, existing)
    else:
        answer = ExamAnswer(
            exam_id=exam_id,
            question_id=payload.question_id,
            selected_choice=payload.selected_choice,
        )
        ExamAnswerRepository.create(db, answer)

    # Update answered count on the exam
    answered_count = db.query(ExamAnswer).filter(
        ExamAnswer.exam_id == exam_id
    ).count()
    exam.answered_questions = answered_count
    ExamRepository.update(db, exam)
    db.commit()
    return {"saved": True}


def submit_exam(db, exam_id: int, user_id: int) -> ExamResultOut:
    """Submit the exam, grade answers, and produce a result."""
    exam = ExamRepository.get_by_id(db, exam_id)
    if exam is None:
        raise QuestionNotFound()
    if exam.user_id != user_id:
        raise QuestionNotFound()
    if exam.status != "IN_PROGRESS":
        raise ExamAlreadySubmitted()

    now = datetime.now(timezone.utc)
    if now > exam.expires_at:
        exam.status = "EXPIRED"
        ExamRepository.update(db, exam)
        db.commit()
        raise ExamExpired()

    # Load all question snapshots for this exam
    exam_questions = ExamQuestionRepository.list_by_exam(db, exam_id)
    exam_answers = ExamAnswerRepository.list_by_exam(db, exam_id)

    # Build a map of question_id -> correct_answer
    correct_map = {eq.question_id: eq.correct_answer for eq in exam_questions}

    correct = 0
    incorrect = 0
    unanswered = 0
    answered_ids = set()

    for answer in exam_answers:
        answered_ids.add(answer.question_id)
        correct_answer = correct_map.get(answer.question_id)
        if correct_answer is None:
            continue
        if answer.selected_choice == correct_answer:
            correct += 1
        else:
            incorrect += 1
            # Record wrong answer
            _record_wrong_answer(
                db, user_id, answer.question_id, exam.id,
                answer.selected_choice or "", correct_answer
            )

    unanswered = exam.total_questions - len(answered_ids)
    score = int(round(correct / max(exam.total_questions, 1) * 100))

    # Update exam
    exam.status = "SUBMITTED"
    exam.submitted_at = now
    exam.correct_answers = correct
    exam.incorrect_answers = incorrect
    exam.unanswered_questions = unanswered
    exam.score = score
    ExamRepository.update(db, exam)

    # Create ExamResult model
    from app.models.exam_result import ExamResult as ExamResultModel

    exam_result = ExamResultModel(
        exam_id=exam.id,
        total_questions=exam.total_questions,
        answered_questions=exam.total_questions - unanswered,
        correct_answers=correct,
        incorrect_answers=incorrect,
        unanswered_questions=unanswered,
        score=score,
        time_taken_seconds=time_taken,
        submitted_at=now,
    )
    db.add(exam_result)
    db.flush()

    # Create study history record
    duration_minutes = int((now - exam.started_at).total_seconds() / 60)
    history = StudyHistory(
        user_id=user_id,
        exam_id=exam.id,
        mode=exam.mode,
        score=score,
        total_questions=exam.total_questions,
        answered_questions=exam.total_questions - unanswered,
        correct_answers=correct,
        duration_minutes=duration_minutes,
    )
    db.add(history)

    db.commit()
    db.refresh(exam_result)
    return ExamResultOut.model_validate(exam_result)


def get_exam_result(db, exam_id: int, user_id: int) -> ExamResultOut:
    from app.models.exam_result import ExamResult as ExamResultModel

    exam = ExamRepository.get_by_id(db, exam_id)
    if exam is None:
        raise QuestionNotFound()
    if exam.user_id != user_id:
        raise QuestionNotFound()

    result = (
        db.query(ExamResultModel)
        .filter(ExamResultModel.exam_id == exam_id)
        .first()
    )
    if result is None:
        raise QuestionNotFound()
    return ExamResultOut.model_validate(result)


def delete_exam(db, exam_id: int, user_id: int) -> None:
    """Delete an exam (only if IN_PROGRESS or SUBMITTED)."""
    exam = ExamRepository.get_by_id(db, exam_id)
    if exam is None:
        raise QuestionNotFound()
    if exam.user_id != user_id:
        raise QuestionNotFound()
    if exam.status not in ("IN_PROGRESS", "SUBMITTED", "EXPIRED", "ABANDONED"):
        raise ValidationError("Cannot delete this examination.")

    ExamAnswerRepository.delete_by_exam(db, exam_id)
    ExamQuestionRepository.delete_by_exam(db, exam_id)
    ExamRepository.delete(db, exam)
    db.commit()


def _record_wrong_answer(
    db, user_id: int, question_id: int, exam_id: int,
    selected_choice: str, correct_answer: str
) -> None:
    """Record or update a wrong answer for the user."""
    existing = WrongAnswerRepository.get_by_user_and_question(
        db, user_id, question_id
    )
    if existing:
        existing.selected_choice = selected_choice
        existing.correct_answer = correct_answer
        existing.attempt_count = (existing.attempt_count or 1) + 1
        existing.resolved = False
        existing.last_incorrect_at = datetime.now(timezone.utc)
        WrongAnswerRepository.update(db, existing)
    else:
        wrong = WrongAnswer(
            user_id=user_id,
            question_id=question_id,
            exam_id=exam_id,
            selected_choice=selected_choice,
            correct_answer=correct_answer,
            resolved=False,
            attempt_count=1,
            last_incorrect_at=datetime.now(timezone.utc),
        )
        WrongAnswerRepository.create(db, wrong)