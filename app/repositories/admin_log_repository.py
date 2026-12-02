"""Admin log repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.admin_log import AdminLog


class AdminLogRepository:
    @staticmethod
    def get_by_id(db: Session, log_id: int) -> AdminLog | None:
        return db.query(AdminLog).filter(AdminLog.id == log_id).first()

    @staticmethod
    def list_logs(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        admin_id: Optional[int] = None,
        action: Optional[str] = None,
    ) -> tuple[list[AdminLog], int]:
        query = db.query(AdminLog)
        if admin_id:
            query = query.filter(AdminLog.admin_id == admin_id)
        if action:
            query = query.filter(AdminLog.action == action)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(AdminLog.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, log: AdminLog) -> AdminLog:
        db.add(log)
        db.flush()
        return log