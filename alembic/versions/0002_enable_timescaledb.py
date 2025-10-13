"""enable timescaledb hypertable"""
from __future__ import annotations

from alembic import op

revision = "0002_enable_timescaledb"
down_revision = "0001_create_classroom_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind is None or bind.dialect.name != "postgresql":
        return
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
    op.execute(
        """
        SELECT create_hypertable(
            'classroom_events',
            'created_at',
            if_not_exists => TRUE,
            migrate_data => TRUE
        )
        """
    )


def downgrade() -> None:
    bind = op.get_bind()
    if bind is None or bind.dialect.name != "postgresql":
        return
    op.execute("SELECT set_table_to_regular_table('public', 'classroom_events')")
