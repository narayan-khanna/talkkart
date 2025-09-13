# User Service

This service handles user authentication, registration, and profile management.

## Tech Stack

- FastAPI
- PostgreSQL with SQLAlchemy
- Alembic for migrations
- Pydantic for data validation
- Docker for containerization

## Setup

1.  Create a `.env` file from the root directory.
2.  Install dependencies: `pip install -r requirements.txt`
3.  Run the application: `uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload`
