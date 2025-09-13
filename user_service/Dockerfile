# Dockerfile for the User Service
FROM python:3.9-slim

WORKDIR /app

# Set environment variables to prevent buffering
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Copy and install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY ./app /app/app
COPY ./alembic /app/alembic
COPY ./alembic.ini /app/

# Command to run the application
# Use --host 0.0.0.0 to make it accessible outside the container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]