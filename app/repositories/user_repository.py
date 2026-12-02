"""User repository."""

from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_by_identifier(db: Session, identifier: str) -> User | None:
        """Lookup a user by username or email (case-insensitive)."""
        return (
            db.query(User)
            .filter(
                (User.username == identifier) | (User.email == identifier)
            )
            .first()
        )

    @staticmethod
    def create(db: Session, user: User) -> User:
        db.add(user)
        db.flush()
        return user

    @staticmethod
    def update(db: Session, user: User) -> User:
        db.add(user)
        db.flush()
        return user

    @staticmethod
    def delete(db: Session, user: User) -> None:
        db.delete(user)
        db.flush()

    @staticmethod
    def list_users(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        role: str | None = None,
        status: str | None = None,
    ) -> tuple[list[User], int]:
        query = db.query(User)
        if search:
            like = f"%{search}%"
            query = query.filter(
                (User.username.ilike(like)) | (User.email.ilike(like))
            )
        if role:
            query = query.filter(User.role == role)
        if status == "active":
            query = query.filter(User.is_active == True)  # noqa: E712
        elif status == "disabled":
            query = query.filter(User.is_active == False)  # noqa: E712

        total = query.count()
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()
        return items, total
