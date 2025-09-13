import sys
from loguru import logger
from app.core.config import get_settings

settings = get_settings()

def setup_logger():
    logger.remove()  # Remove default logger
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
               "<level>{message}</level>",
        backtrace=True,
        diagnose=True
    )
