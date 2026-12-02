"""Question model.

Answer convention: the `answer` field stores the choice key (e.g. "A", "B", "C",
"D"). Choice keys are letter labels. This convention is enforced consistently
across the database, API, exam engine, and grading system.
"""

from datetime import datetime
from sqlalchemy import func, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # choices stored as JSON: [{"key": "A", "text": "..."}, ...]
    choices: Mapped[str] = mapped_column(Text, nullable=False)  # JSON text
    answer: Mapped[str] = mapped_column(String(10), nullable=False)  # choice key
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False, default="NORMAL")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="DRAFT")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    category: Mapped["Category"] = relationship("Category", back_populates="questions")
    exam_questions: Mapped[list["ExamQuestion"]] = relationship(
        "ExamQuestion", back_populates="question", cascade="all, delete-orphan"
    )
    exam_answers: Mapped[list["ExamAnswer"]] = relationship(
        "ExamAnswer", back_populates="question", cascade="all, delete-orphan"
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark", back_populates="question", cascade="all, delete-orphan"
    )
    wrong_answers: Mapped[list["WrongAnswer"]] = relationship(
        "WrongAnswer", back_populates="question", cascade="all, delete-orphan"
    )
    reports: Mapped[list["Report"]] = relationship(
        "Report", back_populates="question", cascade="all, delete-orphan"
    )
