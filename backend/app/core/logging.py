"""Structured logging setup using loguru."""

from __future__ import annotations

import sys

from loguru import logger


def configure_logging(level: str = "INFO", json_logs: bool = False) -> None:
    """Configure application-wide loguru sink."""
    logger.remove()
    fmt = (
        "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | "
        "{extra[session_id]} | {name}:{function}:{line} - {message}"
    )
    logger.configure(extra={"session_id": "-"})
    logger.add(
        sys.stdout,
        level=level.upper(),
        serialize=json_logs,
        format=fmt,
        enqueue=False,
        backtrace=False,
        diagnose=False,
    )

