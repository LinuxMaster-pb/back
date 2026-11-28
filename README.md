# LinuxMaster Question Bank API

A FastAPI-based REST API for managing a question bank with categories, questions, and quizzes.

## Overview

This project provides a complete backend system for a question bank application, built with FastAPI. It includes:

- **Health check** endpoint
- **Category management** - CRUD operations for question categories
- **Question management** - Create, read, update, delete questions
- **Quiz functionality** - Quiz taking and result tracking

## Features

- FastAPI with automatic OpenAPI documentation
- SQLite database with SQLAlchemy ORM
- CORS configured for frontend development
- Structured exception handling
- Modular router organization
- GPLv3 licensed

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/LinuxMaster-pb/back.git
cd back

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run the application
uvicorn app.main:create_app --host 0.0.0.0 --port 8000
```

Alternatively, run directly:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, visit:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Project Structure

```
app/
  core/          # Core configuration and settings
  database/      # Database connection and models
  main.py        # Application factory and entry point
  models/        # SQLAlchemy models
  routers/       # API routers (health, categories, questions, quiz)
  schemas/       # Pydantic models for request/response validation
  services/      # Business logic services
tests/           # Test directory
migrations/      # Alembic database migrations
```

## Environment Variables

See `.env.example` for available configuration options. Key variables:

- `APP_NAME` - Application title (default: "LinuxMaster Question Bank API")
- `DEBUG` - Debug mode (default: False)
- `DATABASE_URL` - Database connection string (default: sqlite:///./app.db)
- `CORS_ORIGINS` - Allowed CORS origins

## License

This project is licensed under the [GNU General Public License v3.0](LICENSE).

## Development

```bash
# Run tests
pytest

# Check types
mypy app/

# Format code
black app/
isort app/
```