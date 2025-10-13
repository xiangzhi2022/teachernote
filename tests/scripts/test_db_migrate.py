"""Tests for database migration helper."""
from __future__ import annotations

from pathlib import Path

from scripts.db_migrate import main
from src.common.config import reset_settings_cache


def test_migrate_skips_when_database_disabled(monkeypatch) -> None:
    monkeypatch.delenv("EVENTS_USE_DATABASE", raising=False)
    reset_settings_cache()
    assert main([]) == 0


def test_migrate_runs_with_sqlite_file(monkeypatch, tmp_path: Path) -> None:
    db_path = tmp_path / "alembic-test.db"
    monkeypatch.setenv("EVENTS_USE_DATABASE", "true")
    monkeypatch.setenv("DATABASE_ASYNC_URL", f"sqlite+aiosqlite:///{db_path}")
    reset_settings_cache()
    assert main([]) == 0
    assert db_path.exists()
    reset_settings_cache()
