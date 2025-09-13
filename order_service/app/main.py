from fastapi import FastAPI
from app.api.routes import orders
from app.core.config import get_settings
from app.db.database import engine, Base
from app.core.logging import setup_logger
from app.core.middleware import LoggingMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi import Request
from sqlalchemy.exc import SQLAlchemyError
from app.exceptions.handlers import global_exception_handler
from prometheus_fastapi_instrumentator import Instrumentator

setup_logger()
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)

# Include API routers
app.include_router(orders.router)
app.add_middleware(LoggingMiddleware)
app.add_exception_handler(Exception, global_exception_handler)
# Auto-create tables on startup (Dev ONLY)
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/health")
def health_check():
    return {"status": "ok"}

Instrumentator().instrument(app).expose(app)
