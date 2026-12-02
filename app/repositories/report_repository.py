"""Report repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.report import Report


class ReportRepository:
    @staticmethod
    def get_by_id(db: Session, report_id: int) -> Report | None:
        return db.query(Report).filter(Report.id == report_id).first()

    @staticmethod
    def list_reports(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
    ) -> tuple[list[Report], int]:
        query = db.query(Report)
        if status:
            query = query.filter(Report.status == status)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(Report.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, report: Report) -> Report:
        db.add(report)
        db.flush()
        return report

    @staticmethod
    def update(db: Session, report: Report) -> Report:
        db.add(report)
        db.flush()
        return report

    @staticmethod
    def delete(db: Session, report: Report) -> None:
        db.delete(report)
        db.flush()