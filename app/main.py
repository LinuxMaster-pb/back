"""FastAPI application factory and entry point.

Wires together:
- Request logging / request-id middleware
- Centralized exception handling (AppException -> standard error envelope)
- All API routers under /api/v1
- Health check endpoints
"""

import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import text

from app.config import settings
from app.database import engine, Base
from app.middleware import RequestLoggingMiddleware
from app.exceptions import AppException

# Routers
from app.routers import admin as admin_router  # noqa: E402
from app.routers import admin_questions as admin_questions_router  # noqa: E402
from app.routers import auth as auth_router  # noqa: E402
from app.routers import bookmarks as bookmarks_router  # noqa: E402
from app.routers import categories as categories_router  # noqa: E402
from app.routers import exams as exams_router  # noqa: E402
from app.routers import notices as notices_router  # noqa: E402
from app.routers import questions as questions_router  # noqa: E402
from app.routers import reports as reports_router  # noqa: E402
from app.routers import statistics as statistics_router  # noqa: E402
from app.routers import study_history as study_history_router  # noqa: E402
from app.routers import users as users_router  # noqa: E402
from app.routers import wrong_answers as wrong_answers_router  # noqa: E402

# ---------------------------------------------------------------------------
# Korean OpenAPI customization
# ---------------------------------------------------------------------------
_KOREAN_TAGS = [
    {"name": "auth", "description": "인증 — 회원가입, 로그인, 토큰 재발급, 로그아웃, 이메일 인증, 비밀번호 재설정"},
    {"name": "users", "description": "사용자 — 내 정보 조회, 수정, 회원 탈퇴"},
    {"name": "categories", "description": "카테고리 — 문제 카테고리 CRUD (관리자 전용)"},
    {"name": "questions", "description": "문제 — 문제 조회, 생성, 수정, 삭제, 상태 변경, 대량 가져오기"},
    {"name": "admin-questions", "description": "관리자 문제 — 문제 상태 변경, 대량 가져오기 (관리자 전용)"},
    {"name": "exams", "description": "시험 — 시험 생성, 목록, 상세, 답안 저장, 제출, 결과, 삭제"},
    {"name": "bookmarks", "description": "북마크 — 문제 북마크 추가, 목록, 삭제"},
    {"name": "wrong-answers", "description": "오답 — 오답 목록, 오답 처리 완료 표시"},
    {"name": "study-history", "description": "학습 이력 — 시험 응시 이력 조회"},
    {"name": "notices", "description": "공지사항 — 공지 목록, 상세, 생성, 수정, 삭제 (관리자 전용)"},
    {"name": "reports", "description": "신고 — 문제 신고, 신고 목록, 처리 상태 변경 (관리자 전용)"},
    {"name": "statistics", "description": "통계 — 대시보드 요약, 카테고리별 문제 분포, 사용자 학습 통계"},
    {"name": "admin", "description": "관리 — 사용자 목록, 대시보드, 감사 로그, 시스템 설정"},
]

_KOREAN_APP_DESCRIPTION = """
# LinuxMaster 문제은행 백엔드 API

이 API는 LinuxMaster 문제은행 플랫폼의 백엔드 서버입니다.

## 주요 기능

- **인증**: 회원가입, 로그인, JWT 토큰 (액세스/리프레시), 로그아웃
- **사용자 관리**: 프로필 조회/수정, 회원 탈퇴
- **카테고리**: 문제 카테고리 관리 (관리자 전용)
- **문제**: 문제 CRUD, 게시/초안 상태 관리, 대량 가져오기
- **시험**: 모의고사/연습시험 생성, 답안 저장, 제출, 채점 결과
- **북마크/오답**: 문제 북마크, 오답 관리
- **학습 이력**: 시험 응시 기록 조회
- **공지사항**: 공지 관리 (관리자 전용)
- **신고**: 문제 신고 및 처리 (관리자 전용)
- **관리**: 사용자 목록, 대시보드 통계, 감사 로그, 시스템 설정 (관리자 전용)

## 인증

대부분의 API는 `Authorization: Bearer <access_token>` 헤더가 필요합니다.
로그인 후 발급된 액세스 토큰을 사용하세요.

## 응답 형식

모든 응답은 다음 표준 봉투 형식을 따릅니다:

성공:
```json
{ "success": true, "data": { ... } }
```

실패:
```json
{ "success": false, "error": { "code": "...", "message": "...", "details": null } }
```
"""


_original_openapi = FastAPI.openapi


def custom_openapi():
    """Generate OpenAPI schema with Korean titles and descriptions."""
    if app.openapi_schema:
        return app.openapi_schema
    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title="LinuxMaster 문제은행 API",
        version=settings.app_version,
        description=_KOREAN_APP_DESCRIPTION,
        routes=app.routes,
    )
    openapi_schema["tags"] = _KOREAN_TAGS
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Create database tables (idempotent). In production, Alembic migrations are
# the source of truth; this is a safety net for local/dev environments.
Base.metadata.create_all(bind=engine)

logger = logging.getLogger("app")


def create_app() -> FastAPI:
    app = FastAPI(
        title="LinuxMaster 문제은행 API",
        version=settings.app_version,
        description=_KOREAN_APP_DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/v1/openapi.json",
    )

    # Korean OpenAPI schema
    app.openapi = custom_openapi  # type: ignore[method-assign]

    # Request ID + structured logging middleware
    app.add_middleware(RequestLoggingMiddleware)

    # CORS middleware — origins from settings (comma-separated env var)
    cors_origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ------------------------------------------------------------------
    # Exception handlers -> standard error envelope
    # ------------------------------------------------------------------
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                },
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        # Map common HTTP exceptions to the standard envelope without leaking internals.
        code = "INVALID_CREDENTIALS" if exc.status_code == 401 else "ERROR"
        if exc.status_code == 403:
            code = "FORBIDDEN"
        elif exc.status_code == 404:
            code = "RESOURCE_NOT_FOUND"
        elif exc.status_code == 409:
            code = "CONFLICT"
        elif exc.status_code == 422:
            code = "VALIDATION_ERROR"
        elif exc.status_code == 429:
            code = "TOO_MANY_REQUESTS"
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": code,
                    "message": str(exc.detail) if exc.detail else "An error occurred.",
                    "details": None,
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        details = {}
        for err in exc.errors():
            field = ".".join(str(loc) for loc in err.get("loc", []) if loc not in ("body", "query", "path"))
            details[field or "body"] = err.get("msg", "Invalid field.")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "The request contains invalid fields.",
                    "details": details,
                },
            },
        )

    # ------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------
    app.include_router(auth_router.router, prefix="/api/v1")
    app.include_router(users_router.router, prefix="/api/v1")
    app.include_router(categories_router.router, prefix="/api/v1")
    app.include_router(questions_router.router, prefix="/api/v1")
    app.include_router(admin_questions_router.router, prefix="/api/v1")
    app.include_router(exams_router.router, prefix="/api/v1")
    app.include_router(bookmarks_router.router, prefix="/api/v1")
    app.include_router(wrong_answers_router.router, prefix="/api/v1")
    app.include_router(study_history_router.router, prefix="/api/v1")
    app.include_router(notices_router.router, prefix="/api/v1")
    app.include_router(reports_router.router, prefix="/api/v1")
    app.include_router(statistics_router.router, prefix="/api/v1")
    app.include_router(admin_router.router, prefix="/api/v1")

    # ------------------------------------------------------------------
    # Health checks (unversioned)
    # ------------------------------------------------------------------
    @app.get("/health/live", status_code=200)
    def liveness():
        return {"status": "ok"}

    @app.get("/health/ready", status_code=200)
    def readiness():
        # Verify the database can be reached.
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return {"status": "ok"}
        except Exception:  # noqa: BLE001
            return JSONResponse(status_code=503, content={"status": "unavailable"})

    return app


app = create_app()
