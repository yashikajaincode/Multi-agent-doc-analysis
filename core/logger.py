
# Call setup_logging() once at app startup. Use get_logger(__name__) in every module.

import logging
import sys
from core.config import get_settings


def setup_logging() -> None:
    settings = get_settings()

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format=settings.log_format,
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # Silence noisy third-party libraries
    for lib in ("httpx", "httpcore", "chromadb", "openai", "uvicorn.access"):
        logging.getLogger(lib).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
