"""Email verification token repository."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.email_verification import EmailVerification


class EmailVerificationRepository:
    @staticmethod
    def get_by_token(db: Session, token: str) -> EmailVerification | None:
        return (
            db.query(EmailVerification)
            .filter(EmailVerification.token == token)
            .first()
        )

    @staticmethod
    def create(db: Session, verification: EmailVerification) -> EmailVerification:
        db.add(verification)
        db.flush()
        return verification

    @staticmethod
    def mark_used(db: Session, verification: EmailVerification) -> None:
        verification.is_used = True
        db.add(verification)
        db.flush()

    @staticmethod
    def delete_unused_for_user(db: Session, user_id: int) -> None:
        db.query(EmailVerification).filter(
            EmailVerification.user_id == user_id,
            EmailVerification.is_used == False,  # noqa: E712
        ).delete(synchronize_session=False)
        db.flush()

    @staticmethod
    def delete_expired(db: Session) -> int:
        now = datetime.now(timezone.utc)
        count = (
            db.query(EmailVerification)
            .filter(EmailVerification.expires_at < now, EmailVerification.is_used == False)  # noqa: E712
            .delete(synchronize_session=False)
        )
        db.flush()
        return count
