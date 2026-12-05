"""Statistics response schemas.

All fields use camelCase JSON aliases via BaseSchema.
"""

from app.schemas.base import BaseSchema


class DashboardStats(BaseSchema):
    """Aggregate platform statistics for admin dashboard."""

    total_questions: int
    published_questions: int
    total_users: int
    total_exam_attempts: int
    average_score: float


class CategoryDistributionItem(BaseSchema):
    """Question count per category."""

    category_id: int
    category_name: str
    question_count: int


class UserStats(BaseSchema):
    """Per-user learning statistics."""

    total_exams_taken: int
    average_score: float
    highest_score: int
    total_study_minutes: int
