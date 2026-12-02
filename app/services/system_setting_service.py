"""System setting service."""

from app.exceptions import QuestionNotFound, ValidationError
from app.repositories.system_setting_repository import SystemSettingRepository
from app.schemas.system_setting import SystemSettingOut


def list_system_settings(db, page: int, page_size: int):
    items, total = SystemSettingRepository.list_settings(
        db, page=page, page_size=page_size
    )
    return [SystemSettingOut.model_validate(s) for s in items], total


def update_system_setting(db, key: str, payload, admin_user_id: int) -> SystemSettingOut:
    setting = SystemSettingRepository.get_by_key(db, key)
    if setting is None:
        raise QuestionNotFound()

    setting.value = payload.value
    SystemSettingRepository.update(db, setting)
    db.commit()
    db.refresh(setting)
    return SystemSettingOut.model_validate(setting)


def create_system_setting(db, payload, admin_user_id: int) -> SystemSettingOut:
    from app.models.system_setting import SystemSetting

    existing = SystemSettingRepository.get_by_key(db, payload.key)
    if existing:
        raise ValidationError(f"Setting '{payload.key}' already exists.")

    setting = SystemSetting(key=payload.key, value=payload.value)
    SystemSettingRepository.create(db, setting)
    db.commit()
    db.refresh(setting)
    return SystemSettingOut.model_validate(setting)