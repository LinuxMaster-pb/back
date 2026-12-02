"""Database connection and session management.

Single source of truth for the SQLAlchemy engine and session factory.
Synchronous access only - we do not mix sync and async database patterns.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.models.base import Base

# Create the engine. For SQLite we need `check_same_thread=False` so the
# same connection can be shared across request threads in tests.
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
    echo=settings.debug,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Yield a database session and ensure it is closed afterwards.

    Intended for use as a FastAPI dependency. Repositories must not call
    this directly; services own transaction boundaries.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
