from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from app.exceptions.custom_exceptions import AppException
from app.core.logging import logger

def register_exception_handlers(app: FastAPI):

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.error("App exception", message=exc.message, payload=exc.payload)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message, "details": exc.payload}
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error("Unhandled server error", error=str(exc))
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error"}
        )
