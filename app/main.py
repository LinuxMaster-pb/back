from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings, Settings
from app.core.exceptions_handlers import install_exception_handlers as install_handlers
from app.routers import auth, health, categories, questions, quiz


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    install_handlers(app)

    # Routers
    app.include_router(health.router, prefix="/api/v1", tags=["health"])
    app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
    app.include_router(categories.router, prefix="/api/v1", tags=["categories"])
    app.include_router(questions.router, prefix="/api/v1", tags=["questions"])
    app.include_router(quiz.router, prefix="/api/v1", tags=["quiz"])

    return app


# Module-level app for convenience
settings = get_settings()
app = create_app(settings)


def get_settings_override():
    return settings