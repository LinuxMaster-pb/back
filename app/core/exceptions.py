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