import sys
import os
from loguru import logger

os.makedirs("logs", exist_ok=True)


def setup_logger():
    logger.remove()

    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )

    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss} | "
        "{level: <8} | "
        "{name}:{function}:{line} - "
        "{message}"
    )

    logger.add(
        sys.stdout,
        format=console_format,
        level="INFO",
        colorize=True,
        backtrace=False,
        diagnose=False
    )

    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        format=file_format,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        backtrace=True,
        diagnose=True
    )

    logger.add(
        "logs/cache_{time:YYYY-MM-DD}.log",
        format=file_format,
        level="DEBUG",
        filter=lambda record: "cache" in record["name"].lower() or "cache" in record["message"].lower(),
        rotation="5 MB",
        retention="3 days",
        compression="zip"
    )

    logger.add(
        "logs/error_{time:YYYY-MM-DD}.log",
        format=file_format,
        level="ERROR",
        rotation="5 MB",
        retention="30 days",
        compression="zip"
    )

    logger.info("✅ Logger initialized successfully")
    return logger


log = setup_logger()