"""Add user ownership to memories.

Revision ID: 0002_memory_ownership
Revises: 0001_user_ownership
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0002_memory_ownership"
down_revision = "0001_user_ownership"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    # If the memories table does not exist yet, there is nothing to alter.
    if "memories" not in tables:
        return

    if "users" not in tables:
        raise RuntimeError(
            "The users table is missing. Run migration "
            "0001_user_ownership before this migration."
        )

    columns = {
        column["name"]
        for column in inspector.get_columns("memories")
    }

    foreign_keys = inspector.get_foreign_keys("memories")

    has_user_fk = any(
        fk.get("referred_table") == "users"
        and fk.get("constrained_columns") == ["user_id"]
        and fk.get("referred_columns") == ["id"]
        for fk in foreign_keys
    )

    # Add the nullable ownership column and/or foreign key.
    if "user_id" not in columns or not has_user_fk:
        with op.batch_alter_table("memories") as batch_op:
            if "user_id" not in columns:
                batch_op.add_column(
                    sa.Column("user_id", sa.Integer(), nullable=True)
                )

            if not has_user_fk:
                batch_op.create_foreign_key(
                    "fk_memories_user_id_users",
                    "users",
                    ["user_id"],
                    ["id"],
                )

    # Create the ownership index if it does not already exist.
    inspector = inspect(bind)
    indexes = {
        index["name"]
        for index in inspector.get_indexes("memories")
    }

    if "ix_memories_user_id" not in indexes:
        op.create_index(
            "ix_memories_user_id",
            "memories",
            ["user_id"],
            unique=False,
        )


def downgrade():
    raise RuntimeError(
        "This migration is intentionally non-reversible to protect "
        "existing memory data."
    )
