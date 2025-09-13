# app/core/logging.py
from loguru import logger
import sys

def setup_logger():
    logger.remove()
    logger.add(sys.stdout, level="INFO", backtrace=True, diagnose=True)
