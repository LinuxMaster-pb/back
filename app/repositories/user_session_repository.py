"""User session repository."""

from sqlalchemy.orm import Session

from app.models.user_session import UserSession


class UserSessionRepository:
    @staticmethod
    def get_by_id(db: Session, session_id: int) -> UserSession | None:
        return db.query(UserSession).filter(UserSession.id == session_id).first()

    @staticmethod
    def get_by_token(db: Session, refresh_token: str) -> UserSession | None:
        return (
            db.query(UserSession)
            .filter(UserSession.refresh_token == refresh_token)
            .first()
        )

    @staticmethod
    def create(db: Session, session: UserSession) -> UserSession:
        db.add(session)
        db.flush()
        return session

    @staticmethod
    def revoke(db: Session, session: UserSession) -> None:
        session.is_revoked = True
        db.add(session)
        db.flush()

    @staticmethod
    def revoke_all_for_user(db: Session, user_id: int) -> int:
        count = (
            db.query(UserSession)
            .filter(UserSession.user_id == user_id, UserSession.is_revoked == False)  # noqa: E712
            .update({UserSession.is_revoked: True}, synchronize_session=False)
        )
        db.flush()
        return count

    @staticmethod
    def list_for_user(
        db: Session, user_id: int, page: int = 1, page_size: int = 20
    ) -> tuple[list[UserSession], int]:
        query = db.query(UserSession).filter(UserSession.user_id == user_id)
        total = query.count()
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()
        return items, total
