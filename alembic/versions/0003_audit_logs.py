"""create audit_logs table"""
from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0003_audit_logs"
down_revision = "0002_enable_timescaledb"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column(
            "timestamp",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column("user_id", sa.String(length=128), nullable=True),
        sa.Column("role", sa.String(length=64), nullable=True),
        sa.Column("action", sa.String(length=128), nullable=False),
        sa.Column("resource", sa.String(length=256), nullable=True),
        sa.Column("session_id", sa.String(length=128), nullable=True),
        sa.Column("class_id", sa.String(length=128), nullable=True),
        sa.Column("client_ip", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True),
    )
    op.create_index(
        "ix_audit_logs_timestamp",
        "audit_logs",
        ["timestamp"],
        unique=False,
    )
    op.create_index(
        "ix_audit_logs_user_timestamp",
        "audit_logs",
        ["user_id", "timestamp"],
        unique=False,
    )
    op.create_index(
        "ix_audit_logs_session_timestamp",
        "audit_logs",
        ["session_id", "timestamp"],
        unique=False,
    )

    bind = op.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        op.execute(
            """
            SELECT create_hypertable(
                'audit_logs',
                'timestamp',
                if_not_exists => TRUE,
                migrate_data => TRUE
            )
            """
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        op.execute("SELECT set_table_to_regular_table('public', 'audit_logs')")
    op.drop_index("ix_audit_logs_session_timestamp", table_name="audit_logs")
    op.drop_index("ix_audit_logs_user_timestamp", table_name="audit_logs")
    op.drop_index("ix_audit_logs_timestamp", table_name="audit_logs")
    op.drop_table("audit_logs")
