# TecherAI Classroom Platform

TecherAI delivers an offline-first classroom assistant. This repository currently provides the skeleton implementation required to iterate on the pipeline, API, and storage layers.

- `src/`
  - `agents/` — `AgentOrchestrator` converts pipeline detections into classroom events.
  - `pipelines/audio/` — `AudioPipeline` plus `stages.py` / `integrations.py` provide testable stubs for denoise, VAD, wake-word, and transcription stages, and can inject RNNoise / Silero / Porcupine / Whisper implementations. Each detection now carries timestamps, audio references, and energy metadata.
  - `services/api/` — FastAPI app exposing `/health`, `/config`, and `/events` endpoints.
  - `services/events/` — Event domain models, repositories (in-memory + SQLAlchemy), and ingestion service.
  - `common/` — Shared configuration and logging helpers.
- `tests/` — Smoke, pipeline, service, and script tests ensure wiring and persistence behaviour.
- `docs/architecture/` — Architecture overview plus database schema drafts (`events-schema.md`).
- `requirements/` — Runtime/dev dependency manifests (`audio.txt` documents optional audio enhancers).
- `scripts/` — Utility scripts, including the audio pipeline benchmark CLI.
- `docker-compose.yml` — Starts a TimescaleDB/Postgres instance for local development (see `docs/architecture/db-local.md`).

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
pip install --upgrade pip
pip install -r requirements/dev.txt
pytest
ruff check src tests scripts
uvicorn src.services.api.app:app --reload
```

## Optional Audio Enhancers

Install extra dependencies when testing RNNoise / Silero VAD / Porcupine integrations:

```bash
pip install -r requirements/audio.txt
```

Missing native dependencies automatically falls back to heuristic implementations.

## Core API

- `GET /health`: readiness probe.
- `GET /config`: inspect the current runtime configuration.
- `GET /metrics`: Prometheus metrics derived from event ingestion (counters, failures, latency histogram).
- `POST /events`: accept detection payloads, persist them (in-memory by default, SQLAlchemy when `EVENTS_USE_DATABASE=true`), and return canonical `ClassroomEvent` objects with `startMs`, `endMs`, `audioReference`, `metadata`, and `storageIds`.

## Benchmark Script

Run the pipeline benchmark with built-in frames or a custom raw/WAV file:

```bash
python -m scripts.benchmark_audio_pipeline 10 --file data/sample.raw --chunk-size 320
```

The CLI automatically reports whether RNNoise / Silero VAD / Porcupine backends are active and prints latency statistics (average + P95).

## Database Configuration

Set the following environment variables to enable SQLAlchemy persistence:

- `EVENTS_USE_DATABASE=true`
- `DATABASE_ASYNC_URL=sqlite+aiosqlite:///./techerai.db` *(or your async Postgres URL, e.g. `postgresql+asyncpg://user:pass@host/db`)*

Schema details and index suggestions live in `docs/architecture/events-schema.md`.

## Roadmap

- Replace placeholder audio stages with production RNNoise / Silero / Porcupine / Whisper integrations and publish end-to-end benchmarks.
- Extend API surface with event ingestion, RBAC, status walls, and database migrations.
- Drive the backlog via `.taskmaster/tasks/tasks.json`, continually updating documentation and tests.

## Database Migration

Run schema creation against the configured async database URL:

`ash
EVENTS_USE_DATABASE=true DATABASE_ASYNC_URL=sqlite+aiosqlite:///./techerai.db \
python -m scripts.db_migrate
`

CI runs this script against in-memory SQLite to ensure metadata stays in sync.



## Local TimescaleDB

Start the database locally:

`ash
docker compose up -d
`

Configure the application:

`ash
export EVENTS_USE_DATABASE=true
export DATABASE_ASYNC_URL=postgresql+asyncpg://techerai:techerai@localhost:5432/techerai
python -m scripts.db_migrate
`

Configure connection pooling / hypertables as the schema evolves. See docs/architecture/db-local.md for more details.


