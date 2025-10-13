"""Logging utilities for the project."""
from __future__ import annotations

import logging

_DEFAULT_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging(level: int = logging.INFO, fmt: str = _DEFAULT_FORMAT) -> None:
    """Configure root logging handlers when the application starts."""

    logging.basicConfig(level=level, format=fmt, force=True)


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a module-level logger with the configured formatting."""

    return logging.getLogger(name or "techerai")
