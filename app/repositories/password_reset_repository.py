"""Password reset token repository."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.password_reset import PasswordReset


class PasswordResetRepository:
    @staticmethod
    def get_by_token(db: Session, token: str) -> PasswordReset | None:
        return (
            db.query(PasswordReset)
            .filter(PasswordReset.token == token)
            .first()
        )

    @staticmethod
    def create(db: Session, password_reset: PasswordReset) -> PasswordReset:
        db.add(password_reset)
        db.flush()
        return password_reset

    @staticmethod
    def mark_used(db: Session, password_reset: PasswordReset) -> None:
        password_reset.is_used = True
        db.add(password_reset)
        db.flush()

    @staticmethod
    def delete_unused_for_user(db: Session, user_id: int) -> None:
        db.query(PasswordReset).filter(
            PasswordReset.user_id == user_id,
            PasswordReset.is_used == False,  # noqa: E712
        ).delete(synchronize_session=False)
        db.flush()
