"""
Centralised structured logging configuration.

Call configure_logging() once during application startup.
"""

import logging
import sys

from packages.config import get_settings


def configure_logging() -> None:
    """Configure root logger with level and format derived from settings."""
    settings = get_settings()

    level = logging.DEBUG if settings.DEBUG else logging.INFO

    logging.basicConfig(
        stream=sys.stdout,
        level=level,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Quiet noisy third-party loggers in production
    if not settings.DEBUG:
        for noisy in ("motor", "pymongo", "httpx", "uvicorn.access"):
            logging.getLogger(noisy).setLevel(logging.WARNING)

    logging.getLogger(__name__).info(
        "Logging configured  [env=%s  level=%s]",
        settings.ENVIRONMENT,
        logging.getLevelName(level),
    )
