"""Database migration helper script."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

from alembic import command
from alembic.config import Config
from src.common.config import get_settings, reset_settings_cache
from src.common.logging import setup_logging

LOGGER = logging.getLogger(__name__)


def _alembic_config(db_url: str) -> Config:
    base_dir = Path(__file__).resolve().parent.parent
    cfg = Config(str(base_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(base_dir / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def main(argv: list[str] | None = None) -> int:
    """Run Alembic migrations up to head."""

    setup_logging()
    settings = get_settings()
    if not settings.events_use_database:
        LOGGER.warning(
            "EVENTS_USE_DATABASE is false; skipping migration. Enable it to run migrations.",
        )
        return 0

    cfg = _alembic_config(settings.database_async_url)
    LOGGER.info("Running Alembic upgrade to head", extra={"url": settings.database_async_url})
    command.upgrade(cfg, "head")
    LOGGER.info("Alembic upgrade complete")
    return 0


if __name__ == "__main__":  # pragma: no cover
    try:
        raise SystemExit(main(sys.argv))
    finally:
        reset_settings_cache()
