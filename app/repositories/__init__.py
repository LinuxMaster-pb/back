"""Repository package exports."""

from app.models.admin_log import AdminLog
from app.models.bookmark import Bookmark
from app.models.email_verification import EmailVerification
from app.models.exam import Exam
from app.models.exam_answer import ExamAnswer
from app.models.exam_question import ExamQuestion
from app.models.password_reset import PasswordReset
from app.models.report import Report
from app.models.study_history import StudyHistory
from app.models.system_setting import SystemSetting
from app.models.user import User
from app.models.user_session import UserSession
from app.models.wrong_answer import WrongAnswer

from app.repositories.admin_log_repository import AdminLogRepository
from app.repositories.bookmark_repository import BookmarkRepository
from app.repositories.email_verification_repository import EmailVerificationRepository
from app.repositories.exam_repository import (
    ExamAnswerRepository,
    ExamQuestionRepository,
    ExamRepository,
)
from app.repositories.notice_repository import NoticeRepository
from app.repositories.password_reset_repository import PasswordResetRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.study_history_repository import StudyHistoryRepository
from app.repositories.system_setting_repository import SystemSettingRepository
from app.repositories.user_repository import UserRepository
from app.repositories.user_session_repository import UserSessionRepository
from app.repositories.statistics_repository import StatisticsRepository
from app.repositories.wrong_answer_repository import WrongAnswerRepository

__all__ = [
    "AdminLog",
    "AdminLogRepository",
    "Bookmark",
    "BookmarkRepository",
    "EmailVerification",
    "EmailVerificationRepository",
    "Exam",
    "ExamAnswer",
    "ExamAnswerRepository",
    "ExamQuestion",
    "ExamQuestionRepository",
    "ExamRepository",
    "Notice",
    "NoticeRepository",
    "PasswordReset",
    "PasswordResetRepository",
    "Question",
    "QuestionRepository",
    "Report",
    "ReportRepository",
    "StatisticsRepository",
    "StudyHistory",
    "StudyHistoryRepository",
    "SystemSetting",
    "SystemSettingRepository",
    "User",
    "UserRepository",
    "UserSession",
    "UserSessionRepository",
    "WrongAnswer",
    "WrongAnswerRepository",
]