"""Custom application exceptions and centralized error-code registry.

Every expected failure maps to a documented error code and HTTP status.
Routers raise these exceptions; the exception handler in main.py converts
them to the standard error envelope. Internal exception details are never
leaked to the client.
"""

from typing import Any, Optional


class AppException(Exception):
    """Base application exception with an error code, HTTP status, and message."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: Optional[dict] = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


# ---------------------------------------------------------------------------
# Authentication errors
# ---------------------------------------------------------------------------
class InvalidCredentials(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_CREDENTIALS",
            message="Invalid credentials.",
            status_code=401,
        )


class InvalidRefreshToken(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_REFRESH_TOKEN",
            message="Invalid refresh token.",
            status_code=401,
        )


class RefreshTokenExpired(AppException):
    def __init__(self):
        super().__init__(
            code="REFRESH_TOKEN_EXPIRED",
            message="Refresh token has expired.",
            status_code=401,
        )


class RefreshTokenRevoked(AppException):
    def __init__(self):
        super().__init__(
            code="REFRESH_TOKEN_REVOKED",
            message="Refresh token has been revoked.",
            status_code=401,
        )


class EmailNotVerified(AppException):
    def __init__(self):
        super().__init__(
            code="EMAIL_NOT_VERIFIED",
            message="Email is not verified.",
            status_code=403,
        )


class AccountDisabled(AppException):
    def __init__(self):
        super().__init__(
            code="ACCOUNT_DISABLED",
            message="Account is disabled.",
            status_code=403,
        )


class InvalidVerificationToken(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_VERIFICATION_TOKEN",
            message="Invalid verification token.",
            status_code=400,
        )


class VerificationTokenExpired(AppException):
    def __init__(self):
        super().__init__(
            code="VERIFICATION_TOKEN_EXPIRED",
            message="Verification token has expired.",
            status_code=410,
        )


class EmailAlreadyVerified(AppException):
    def __init__(self):
        super().__init__(
            code="EMAIL_ALREADY_VERIFIED",
            message="Email is already verified.",
            status_code=409,
        )


class InvalidCurrentPassword(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_CURRENT_PASSWORD",
            message="Current password is incorrect.",
            status_code=401,
        )


class PasswordPolicyViolation(AppException):
    def __init__(self, details: Optional[dict] = None):
        super().__init__(
            code="PASSWORD_POLICY_VIOLATION",
            message="Password does not meet policy requirements.",
            status_code=422,
            details=details,
        )


# ---------------------------------------------------------------------------
# Resource errors
# ---------------------------------------------------------------------------
class ResourceNotFound(AppException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            code=f"{resource.upper().replace(' ', '_')}_NOT_FOUND",
            message=f"{resource} not found.",
            status_code=404,
        )


class UserNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="User")


class CategoryNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Category")


class QuestionNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Question")


class ExamNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Exam")


class NoticeNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Notice")


class ReportNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Report")


class SessionNotFound(ResourceNotFound):
    def __init__(self):
        super().__init__(resource="Session")


# ---------------------------------------------------------------------------
# Conflict / duplicate errors
# ---------------------------------------------------------------------------
class UsernameAlreadyExists(AppException):
    def __init__(self):
        super().__init__(
            code="USERNAME_ALREADY_EXISTS",
            message="Username is already taken.",
            status_code=409,
        )


class EmailAlreadyExists(AppException):
    def __init__(self):
        super().__init__(
            code="EMAIL_ALREADY_EXISTS",
            message="Email is already registered.",
            status_code=409,
        )


class CategoryAlreadyExists(AppException):
    def __init__(self):
        super().__init__(
            code="CATEGORY_ALREADY_EXISTS",
            message="Category already exists.",
            status_code=409,
        )


class CategoryNameAlreadyExists(AppException):
    def __init__(self):
        super().__init__(
            code="CATEGORY_NAME_ALREADY_EXISTS",
            message="Category name already exists.",
            status_code=409,
        )


class CategoryInUse(AppException):
    def __init__(self):
        super().__init__(
            code="CATEGORY_IN_USE",
            message="Category is in use and cannot be deleted.",
            status_code=409,
        )


class BookmarkAlreadyExists(AppException):
    def __init__(self):
        super().__init__(
            code="BOOKMARK_ALREADY_EXISTS",
            message="Bookmark already exists.",
            status_code=409,
        )


# ---------------------------------------------------------------------------
# Validation / business-rule errors
# ---------------------------------------------------------------------------
class ValidationError(AppException):
    def __init__(self, message: str, details: Optional[dict] = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            status_code=422,
            details=details,
        )


class InvalidQuestion(AppException):
    def __init__(self, message: str = "Invalid question."):
        super().__init__(
            code="INVALID_QUESTION",
            message=message,
            status_code=422,
        )


class InvalidExamConfiguration(AppException):
    def __init__(self, message: str = "Invalid examination configuration."):
        super().__init__(
            code="INVALID_EXAM_CONFIGURATION",
            message=message,
            status_code=422,
        )


class InsufficientQuestions(AppException):
    def __init__(self):
        super().__init__(
            code="INSUFFICIENT_QUESTIONS",
            message="Not enough eligible questions to create the examination.",
            status_code=400,
        )


class InvalidSelectedChoice(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_SELECTED_CHOICE",
            message="Invalid selected choice.",
            status_code=422,
        )


# ---------------------------------------------------------------------------
# Examination state errors
# ---------------------------------------------------------------------------
class ExamAlreadySubmitted(AppException):
    def __init__(self):
        super().__init__(
            code="EXAM_ALREADY_SUBMITTED",
            message="Examination has already been submitted.",
            status_code=409,
        )


class ExamExpired(AppException):
    def __init__(self):
        super().__init__(
            code="EXAM_EXPIRED",
            message="Examination has expired.",
            status_code=409,
        )


class QuestionNotInExam(AppException):
    def __init__(self):
        super().__init__(
            code="QUESTION_NOT_IN_EXAM",
            message="Question is not part of this examination.",
            status_code=404,
        )
