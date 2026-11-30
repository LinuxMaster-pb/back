from typing import Literal


INTERNAL_SERVER_ERROR_CODE = "INTERNAL_SERVER_ERROR"


class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message


class NotFoundError(AppError):
    def __init__(self, code: str) -> None:
        super().__init__(status_code=404, code=code, message=code)


class ConflictError(AppError):
    def __init__(self, code: str) -> None:
        super().__init__(status_code=409, code=code, message=code)


class BadRequestError(AppError):
    def __init__(self, code: str) -> None:
        super().__init__(status_code=400, code=code, message=code)


class ValidationAppError(AppError):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(status_code=status_code, code=code, message=message)


class UnauthorizedError(AppError):
    def __init__(self, code: str = "UNAUTHORIZED", message: str | None = None) -> None:
        super().__init__(status_code=401, code=code, message=message or code)


class ForbiddenError(AppError):
    def __init__(self, code: str = "FORBIDDEN", message: str | None = None) -> None:
        super().__init__(status_code=403, code=code, message=message or code)


# Auth error constants
UNAUTHORIZED = "UNAUTHORIZED"
TOKEN_EXPIRED = "TOKEN_EXPIRED"
TOKEN_REVOKED = "TOKEN_REVOKED"
