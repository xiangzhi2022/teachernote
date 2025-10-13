"""align classroom event schema with enum constraints"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0004_event_schema_constraints"
down_revision = "0003_audit_logs"
branch_labels = None
depends_on = None


ACTION_TYPES = (
    "speech",
    "wake_word",
    "praise",
    "reminder",
    "question",
    "note",
    "other",
)

VISIBILITY_SCOPES = (
    "teacher_only",
    "staff",
    "guardian",
)


def upgrade() -> None:
    with op.batch_alter_table("classroom_events") as batch:
        batch.alter_column("event_type", new_column_name="action_type")
        batch.alter_column("transcript", new_column_name="text")
        batch.alter_column("confidence", new_column_name="asr_confidence")
        batch.alter_column("audio_reference", new_column_name="audio_ref")

    op.add_column(
        "classroom_events",
        sa.Column("teacher_id", sa.String(length=64), nullable=False, server_default="unknown"),
    )
    op.add_column(
        "classroom_events",
        sa.Column("class_id", sa.String(length=64), nullable=False, server_default="unknown"),
    )
    op.add_column("classroom_events", sa.Column("student_id", sa.String(length=64), nullable=True))
    op.add_column(
        "classroom_events",
        sa.Column("action_value", sa.String(length=128), nullable=True),
    )
    op.add_column(
        "classroom_events",
        sa.Column(
            "visibility_scope",
            sa.String(length=32),
            nullable=False,
            server_default=VISIBILITY_SCOPES[0],
        ),
    )

    op.execute(
        sa.text(
            "UPDATE classroom_events SET action_type = :fallback WHERE action_type IS NULL OR action_type = ''"
        ),
        {"fallback": ACTION_TYPES[-1]},
    )
    op.execute(
        sa.text(
            "UPDATE classroom_events SET text = '' WHERE text IS NULL"
        )
    )
    op.execute(
        sa.text(
            "UPDATE classroom_events SET asr_confidence = 0 WHERE asr_confidence IS NULL"
        )
    )
    op.execute(
        sa.text(
            "UPDATE classroom_events SET visibility_scope = :default WHERE visibility_scope IS NULL OR visibility_scope = ''"
        ),
        {"default": VISIBILITY_SCOPES[0]},
    )

    with op.batch_alter_table("classroom_events") as batch:
        batch.alter_column("teacher_id", server_default=None)
        batch.alter_column("class_id", server_default=None)
        batch.alter_column("visibility_scope", server_default=None)
        batch.create_check_constraint(
            "ck_classroom_events_action_type",
            f"action_type IN ({', '.join(f"'{value}'" for value in ACTION_TYPES)})",
        )
        batch.create_check_constraint(
            "ck_classroom_events_visibility_scope",
            f"visibility_scope IN ({', '.join(f"'{value}'" for value in VISIBILITY_SCOPES)})",
        )
        batch.create_check_constraint(
            "ck_classroom_events_asr_confidence",
            "asr_confidence >= 0.0 AND asr_confidence <= 1.0",
        )

    op.create_index(
        "ix_classroom_events_class_created",
        "classroom_events",
        ["class_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_classroom_events_class_created", table_name="classroom_events")

    with op.batch_alter_table("classroom_events") as batch:
        batch.drop_constraint("ck_classroom_events_asr_confidence", type_="check")
        batch.drop_constraint("ck_classroom_events_visibility_scope", type_="check")
        batch.drop_constraint("ck_classroom_events_action_type", type_="check")

    op.drop_column("classroom_events", "visibility_scope")
    op.drop_column("classroom_events", "action_value")
    op.drop_column("classroom_events", "student_id")
    op.drop_column("classroom_events", "class_id")
    op.drop_column("classroom_events", "teacher_id")

    with op.batch_alter_table("classroom_events") as batch:
        batch.alter_column("action_type", new_column_name="event_type")
        batch.alter_column("text", new_column_name="transcript")
        batch.alter_column("asr_confidence", new_column_name="confidence")
        batch.alter_column("audio_ref", new_column_name="audio_reference")
