"""User service — business rules for profile and account management."""

from app.database import SessionLocal
from app.exceptions import UsernameAlreadyExists, ValidationError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.security import hash_password
from app.schemas.user import UserOut


def get_me(db, user_id: int) -> UserOut:
    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        from app.exceptions import UserNotFound

        raise UserNotFound()
    return UserOut.model_validate(user)


def update_me(db, user_id: int, payload) -> UserOut:
    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        from app.exceptions import UserNotFound

        raise UserNotFound()

    if payload.username is not None:
        existing = UserRepository.get_by_username(db, payload.username)
        if existing and existing.id != user_id:
            raise UsernameAlreadyExists()
        user.username = payload.username

    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


def delete_me(db, user_id: int, password: str) -> None:
    """Delete account with password confirmation.

    Soft-delete: mark is_active=False and revoke sessions.
    Historical data (questions, exams) is preserved.
    """
    from app.exceptions import InvalidCurrentPassword
    from app.repositories.user_session_repository import UserSessionRepository

    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        from app.exceptions import UserNotFound

        raise UserNotFound()

    # Verify password confirmation
    from app.security import verify_password

    if not verify_password(password, user.password_hash):
        raise InvalidCurrentPassword()

    # Revoke active sessions
    UserSessionRepository.revoke_all_for_user(db, user_id)

    # Soft-delete per data-retention policy
    user.is_active = False
    db.add(user)
    db.commit()
