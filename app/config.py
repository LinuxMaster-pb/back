"""Application configuration loaded from environment variables."""

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings.

    All values are read from environment variables (or a `.env` file).
    Secrets must never be hard-coded.
    """

    # Application
    app_name: str = "linuxmaster-pb-backend"
    app_version: str = "0.1.0"
    environment: str = Field("development", alias="ENVIRONMENT")
    debug: bool = Field(True, alias="DEBUG")

    # Database
    database_url: str = Field("sqlite:///./linuxmaster.db", alias="DATABASE_URL")

    # Security
    secret_key: str = Field("change-me-in-production", alias="SECRET_KEY")
    algorithm: str = Field("HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(15, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(7, alias="REFRESH_TOKEN_EXPIRE_DAYS")

    # Argon2id parameters
    argon2_time_cost: int = Field(3, alias="ARGON2_TIME_COST")
    argon2_memory_cost: int = Field(65536, alias="ARGON2_MEMORY_COST")
    argon2_parallelism: int = Field(4, alias="ARGON2_PARALLELISM")

    # Email verification (no external SMTP in this version)
    email_verification_enabled: bool = Field(False, alias="EMAIL_VERIFICATION_ENABLED")
    verification_token_expire_hours: int = Field(24, alias="VERIFICATION_TOKEN_EXPIRE_HOURS")
    reset_token_expire_hours: int = Field(1, alias="RESET_TOKEN_EXPIRE_HOURS")

    # Rate limits (requests per minute per endpoint)
    rate_limit_login: int = Field(10, alias="RATE_LIMIT_LOGIN")
    rate_limit_register: int = Field(10, alias="RATE_LIMIT_REGISTER")

    # CORS
    cors_origins: str = Field(
        "http://localhost:3000,http://127.0.0.1:3000,https://linuxcore.kro.kr", alias="CORS_ORIGINS"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
