from typing import Generic, TypeVar
from sqlalchemy.orm import Session


T = TypeVar("T", bound=object)


class Repository(Generic[T]):
    """Base repository - flush-only, never commit. Services own transactions."""

    def flush(self, db: Session) -> None:
        db.flush()

    def refresh(self, db: Session, obj) -> None:
        db.refresh(obj)