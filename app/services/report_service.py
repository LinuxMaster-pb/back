"""Report service."""

from app.exceptions import QuestionNotFound, ValidationError
from app.models.question import Question
from app.models.report import Report
from app.repositories.question_repository import QuestionRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.report import ReportOut


def create_report(db, user_id: int, payload) -> ReportOut:
    """Create a report about a question."""
    question = QuestionRepository.get_by_id(db, payload.question_id)
    if question is None:
        raise QuestionNotFound()

    report = Report(
        user_id=user_id,
        question_id=payload.question_id,
        reason=payload.reason,
        description=payload.description,
        status="PENDING",
    )
    ReportRepository.create(db, report)
    db.commit()
    db.refresh(report)
    return ReportOut.model_validate(report)


def list_reports(
    db, page: int, page_size: int, status: str | None
):
    items, total = ReportRepository.list_reports(
        db, page=page, page_size=page_size, status=status
    )
    return [ReportOut.model_validate(r) for r in items], total


def update_report(db, report_id: int, payload, admin_user_id: int) -> ReportOut:
    report = ReportRepository.get_by_id(db, report_id)
    if report is None:
        raise QuestionNotFound()

    if payload.status is not None:
        report.status = payload.status
    if payload.admin_comment is not None:
        report.admin_comment = payload.admin_comment

    ReportRepository.update(db, report)
    db.commit()
    db.refresh(report)
    return ReportOut.model_validate(report)