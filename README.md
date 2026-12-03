# LinuxMaster Question Bank — Backend

Production-oriented FastAPI backend for the LinuxMaster examination and learning platform.

## Technology stack
- Python 3.10+, FastAPI, Pydantic v2
- SQLAlchemy 2.0 (synchronous, consistent across the app)
- Alembic migrations
- MySQL-compatible via PyMySQL (SQLite for local dev/tests)
- JWT access + refresh tokens, Argon2id password hashing
- Pytest + HTTPX integration tests

## Setup
```bash
# 1. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -e .

# 3. Copy environment config and adjust
cp .env.example .env

# 4. Run database migrations
alembic upgrade head

# 5. Start the server
uvicorn app.main:app --reload
```

API base URL: `https://linuxmaster.run.place/api/v1`
Health: `GET /health/live`, `GET /health/ready`

프론트엔드 연동 문서: `API_DOCS.html` (정적 연동 가이드, 예시 코드, 인증 흐름, 에러 처리)
대화형 테스트: `swagger.html` (Swagger UI, 참고용)
OpenAPI 스펙: `openapi.json`

## Testing
```bash
# Tests run against SQLite (no external database required)
pytest
```

## Database
Migrations are additive. Run `alembic upgrade head` to apply. Never reset a production database.
