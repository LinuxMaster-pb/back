"""Pytest configuration: test database and TestClient."""

import os

# Point the app at a throwaway SQLite database for tests BEFORE importing app.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_linuxmaster.db")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DEBUG", "false")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.database import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """Clear all data from every table before each test for isolation."""
    db = SessionLocal()
    try:
        # Delete from all tables in reverse dependency order to avoid FK issues.
        tables = [
            "exam_results",
            "exam_answers",
            "exam_questions",
            "study_history",
            "wrong_answers",
            "bookmarks",
            "reports",
            "password_resets",
            "email_verifications",
            "user_sessions",
            "exams",
            "questions",
            "categories",
            "notices",
            "system_settings",
            "admin_logs",
            "users",
        ]
        for table in tables:
            db.execute(text(f"DELETE FROM {table}"))
        db.commit()
    finally:
        db.close()
