
"""Add missing timestamps to existing conversations.

Revision ID: 0004_add_conversation_timestamps
Revises: 0003_create_core_tables
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0004_add_conversation_timestamps"
down_revision = "0003_create_core_tables"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)

    if "conversations" not in inspector.get_table_names():
        raise RuntimeError(
            "The conversations table is missing."
        )

    columns = {
        column["name"]
        for column in inspector.get_columns("conversations")
    }

    missing = []

    if "created_at" not in columns:
        missing.append(
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=True,
            )
        )

    if "updated_at" not in columns:
        missing.append(
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=True,
            )
        )

    if missing:
        with op.batch_alter_table("conversations") as batch:
            for column in missing:
                batch.add_column(column)

    # Preserve existing records and populate their missing timestamps.
    op.execute(
        sa.text(
            """
            UPDATE conversations
            SET
                created_at = COALESCE(
                    created_at,
                    CURRENT_TIMESTAMP
                ),
                updated_at = COALESCE(
                    updated_at,
                    created_at,
                    CURRENT_TIMESTAMP
                )
            """
        )
    )

    # Enforce the non-null requirement used by the application.
    inspector = inspect(bind)
    columns = {
        column["name"]: column
        for column in inspector.get_columns("conversations")
    }

    with op.batch_alter_table("conversations") as batch:
        for name in ("created_at", "updated_at"):
            if columns[name]["nullable"]:
                batch.alter_column(
                    name,
                    existing_type=sa.DateTime(timezone=True),
                    nullable=False,
                )


def downgrade():
    raise RuntimeError(
        "This migration is intentionally non-reversible "
        "to protect existing conversation data."
    )
