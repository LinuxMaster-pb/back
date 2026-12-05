"""Router package exports."""

from app.routers import admin as admin_router
from app.routers import admin_questions as admin_questions_router
from app.routers import auth as auth_router
from app.routers import bookmarks as bookmarks_router
from app.routers import categories as categories_router
from app.routers import exams as exams_router
from app.routers import notices as notices_router
from app.routers import questions as questions_router
from app.routers import reports as reports_router
from app.routers import statistics as statistics_router
from app.routers import study_history as study_history_router
from app.routers import users as users_router
from app.routers import wrong_answers as wrong_answers_router

__all__ = [
    "admin_router",
    "admin_questions_router",
    "auth_router",
    "bookmarks_router",
    "categories_router",
    "exams_router",
    "notices_router",
    "questions_router",
    "reports_router",
    "statistics_router",
    "study_history_router",
    "users_router",
    "wrong_answers_router",
]