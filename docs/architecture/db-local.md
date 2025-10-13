# Local Database Setup

This repository includes a `docker-compose.yml` that starts a TimescaleDB/Postgres instance for local development.

## Quick Start

```bash
docker compose up -d
```

Connect using the default credentials:

- Host: `localhost`
- Port: `5432`
- Database: `timescaledb`
- User: `postgres`
- Password: `password`

Set the TecherAI application to use the database:

```bash
export EVENTS_USE_DATABASE=true
export DATABASE_ASYNC_URL="postgresql+asyncpg://postgres:password@localhost:5432/timescaledb"
python -m scripts.db_migrate
```

Optional: load sample data or run TimescaleDB hypertable conversions once schema stabilises.

## Alembic Workflow

Generate a new revision after updating SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe change"
```

Apply migrations:

```bash
python -m scripts.db_migrate
```

The helper script sets the connection string from environment variables and runs `alembic upgrade head`. Run inside WSL where TimescaleDB is accessible.
