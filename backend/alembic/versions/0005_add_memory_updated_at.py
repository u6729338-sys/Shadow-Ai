
"""Add missing updated_at column to existing memories.

Revision ID: 0005_add_memory_updated_at
Revises: 0004_add_conversation_timestamps
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0005_add_memory_updated_at"
down_revision = "0004_add_conversation_timestamps"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)

    if "memories" not in inspector.get_table_names():
        raise RuntimeError(
            "The memories table is missing."
        )

    columns = {
        column["name"]: column
        for column in inspector.get_columns("memories")
    }

    if "updated_at" not in columns:
        with op.batch_alter_table("memories") as batch:
            batch.add_column(
                sa.Column(
                    "updated_at",
                    sa.DateTime(timezone=True),
                    nullable=True,
                )
            )

    # Preserve existing records and populate their missing timestamps.
    op.execute(
        sa.text(
            """
            UPDATE memories
            SET updated_at = COALESCE(
                updated_at,
                created_at,
                CURRENT_TIMESTAMP
            )
            """
        )
    )

    inspector = inspect(bind)
    columns = {
        column["name"]: column
        for column in inspector.get_columns("memories")
    }

    if columns["updated_at"]["nullable"]:
        with op.batch_alter_table("memories") as batch:
            batch.alter_column(
                "updated_at",
                existing_type=sa.DateTime(timezone=True),
                nullable=False,
            )


def downgrade():
    raise RuntimeError(
        "This migration is intentionally non-reversible "
        "to protect existing memory data."
    )
