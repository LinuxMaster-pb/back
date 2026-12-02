"""System setting repository."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting


class SystemSettingRepository:
    @staticmethod
    def get_by_id(db: Session, setting_id: int) -> SystemSetting | None:
        return (
            db.query(SystemSetting).filter(SystemSetting.id == setting_id).first()
        )

    @staticmethod
    def get_by_key(db: Session, key: str) -> SystemSetting | None:
        return (
            db.query(SystemSetting).filter(SystemSetting.key == key).first()
        )

    @staticmethod
    def list_settings(
        db: Session,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[SystemSetting], int]:
        query = db.query(SystemSetting)
        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(SystemSetting.key.asc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return items, total

    @staticmethod
    def create(db: Session, setting: SystemSetting) -> SystemSetting:
        db.add(setting)
        db.flush()
        return setting

    @staticmethod
    def update(db: Session, setting: SystemSetting) -> SystemSetting:
        db.add(setting)
        db.flush()
        return setting

    @staticmethod
    def delete(db: Session, setting: SystemSetting) -> None:
        db.delete(setting)
        db.flush()