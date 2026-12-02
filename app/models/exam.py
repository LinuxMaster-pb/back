"""Examination model."""

from datetime import datetime
from sqlalchemy import func, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Exam(Base):
    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    mode: Mapped[str] = mapped_column(String(20), nullable=False)  # PRACTICE / MOCK
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="IN_PROGRESS"
    )  # IN_PROGRESS / SUBMITTED / EXPIRED / ABANDONED
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    answered_questions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    correct_answers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    incorrect_answers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unanswered_questions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="exams")
    exam_questions: Mapped[list["ExamQuestion"]] = relationship(
        "ExamQuestion", back_populates="exam", cascade="all, delete-orphan"
    )
    exam_answers: Mapped[list["ExamAnswer"]] = relationship(
        "ExamAnswer", back_populates="exam", cascade="all, delete-orphan"
    )
    exam_result: Mapped["ExamResult | None"] = relationship(
        "ExamResult", back_populates="exam", uselist=False, cascade="all, delete-orphan"
    )
    study_history: Mapped[list["StudyHistory"]] = relationship(
        "StudyHistory", back_populates="exam", cascade="all, delete-orphan"
    )
    wrong_answers: Mapped[list["WrongAnswer"]] = relationship(
        "WrongAnswer", back_populates="exam", cascade="all, delete-orphan"
    )
