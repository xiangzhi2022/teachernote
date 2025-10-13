"""FastAPI dependency providers."""
from __future__ import annotations

import logging
from functools import lru_cache

from sqlalchemy.exc import SQLAlchemyError

from src.common.config import get_settings
from src.services.events.database import (
    create_async_engine_from_url,
    create_session_factory,
)
from src.services.events.publisher import NatsEventPublisher, NullEventPublisher
from src.services.events.repository import EventRepository, InMemoryEventRepository
from src.services.events.service import EventIngestService
from src.services.events.sqlalchemy_repository import SqlAlchemyEventRepository

_LOGGER = logging.getLogger(__name__)


@lru_cache
def get_event_repository() -> EventRepository:
    settings = get_settings()
    if settings.events_use_database:
        try:
            engine = create_async_engine_from_url(settings.database_async_url)
            session_factory = create_session_factory(engine)
            return SqlAlchemyEventRepository(session_factory)
        except SQLAlchemyError:  # pragma: no cover - misconfiguration fallback
            _LOGGER.exception(
                "Failed to initialise SQLAlchemy repository; falling back to memory store",
            )
        except Exception:  # pragma: no cover - unexpected failure
            _LOGGER.exception(
                "Unexpected error initialising repository; falling back to memory store",
            )
    return InMemoryEventRepository()


@lru_cache
def get_event_publisher() -> NullEventPublisher | NatsEventPublisher:
    settings = get_settings()
    if settings.events_use_nats:
        try:
            return NatsEventPublisher(settings.nats_url)
        except Exception:  # pragma: no cover - missing dependency / connection failure
            _LOGGER.exception("Failed to initialise NATS publisher; falling back to null publisher")
    return NullEventPublisher()


def get_event_ingest_service() -> EventIngestService:
    return EventIngestService(get_event_repository(), publisher=get_event_publisher())
