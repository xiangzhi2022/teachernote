"""create classroom_events table"""
from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0001_create_classroom_events"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "classroom_events",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("session_id", sa.String(), nullable=False),
        sa.Column("teacher_id", sa.String(), nullable=True),
        sa.Column("student_id", sa.String(), nullable=True),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("transcript", sa.String(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("start_index", sa.Integer(), nullable=True),
        sa.Column("end_index", sa.Integer(), nullable=True),
        sa.Column("start_ms", sa.Integer(), nullable=True),
        sa.Column("end_ms", sa.Integer(), nullable=True),
        sa.Column("audio_reference", sa.String(), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_classroom_events_session_created",
        "classroom_events",
        ["session_id", "created_at"],
        unique=False,
    )

    bind = op.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        op.create_index(
            "ix_classroom_events_metadata",
            "classroom_events",
            ["metadata"],
            postgresql_using="gin",
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        op.drop_index("ix_classroom_events_metadata", table_name="classroom_events")
    op.drop_index("ix_classroom_events_session_created", table_name="classroom_events")
    op.drop_table("classroom_events")
