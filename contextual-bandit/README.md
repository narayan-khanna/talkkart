# Contextual Bandit Service

Minimal starter for a contextual bandit service using FastAPI.

Run locally:
1. pip install -r requirements.txt
2. uvicorn app.main:app --reload --port 8005

Endpoints:
- POST /next_actions  -> returns candidate actions & chosen index
