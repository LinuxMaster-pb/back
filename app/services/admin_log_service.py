"""Admin log service."""

from app.repositories.admin_log_repository import AdminLogRepository
from app.schemas.admin_log import AdminLogOut


def log_admin_action(
    db, admin_id: int, action: str, target_resource: str,
    target_id: str | None = None, log_metadata: str | None = None
) -> AdminLogOut:
    from app.models.admin_log import AdminLog

    log = AdminLog(
        admin_id=admin_id,
        action=action,
        target_resource=target_resource,
        target_id=target_id,
        log_metadata=log_metadata,
    )
    AdminLogRepository.create(db, log)
    db.commit()
    db.refresh(log)
    return AdminLogOut.model_validate(log)


def list_admin_logs(
    db, page: int, page_size: int, admin_id: int | None, action: str | None
):
    items, total = AdminLogRepository.list_logs(
        db, page=page, page_size=page_size, admin_id=admin_id, action=action
    )
    return [AdminLogOut.model_validate(l) for l in items], total