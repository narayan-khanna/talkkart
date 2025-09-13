# app/core/exceptions.py
from fastapi import Request
from fastapi.responses import JSONResponse
from loguru import logger
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_500_INTERNAL_SERVER_ERROR

class CartException(Exception):
    """Custom exception for cart-related errors."""
    def __init__(self, message: str, status_code: int = HTTP_400_BAD_REQUEST):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

async def cart_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for CartException.
    This signature with `exc: Exception` satisfies the type checker.
    We then check the instance type at runtime.
    """
    # Check if the exception is the one we want to handle
    if isinstance(exc, CartException):
        logger.error(f"CartException handled: {exc.message} (Status: {exc.status_code})")
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message}
        )

    # If it's some other unhandled exception, you can log it and return a generic 500 error
    # This is a good practice for a global handler.
    logger.exception(f"An unexpected error occurred: {exc}")
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred."}
    )
