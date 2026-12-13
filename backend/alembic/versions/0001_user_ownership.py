
"""Add users table and conversation ownership.

Revision ID: 0001_user_ownership
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0001_user_ownership"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)

    # Create the users table if it does not already exist.
    if "users" not in inspector.get_table_names():
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("username", sa.String(length=80), nullable=False),
            sa.Column("password_hash", sa.String(length=255), nullable=False),
            sa.Column(
                "is_owner",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
            sa.Column(
                "is_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.UniqueConstraint("username", name="uq_users_username"),
        )

        op.create_index(
            "ix_users_id",
            "users",
            ["id"],
            unique=False,
        )
        op.create_index(
            "ix_users_username",
            "users",
            ["username"],
            unique=False,
        )

    # Add nullable ownership to existing conversations.
    inspector = inspect(bind)
    if "conversations" in inspector.get_table_names():
        columns = {
            column["name"]
            for column in inspector.get_columns("conversations")
        }

        if "user_id" not in columns:
            with op.batch_alter_table("conversations") as batch_op:
                batch_op.add_column(
                    sa.Column("user_id", sa.Integer(), nullable=True)
                )
                batch_op.create_foreign_key(
                    "fk_conversations_user_id_users",
                    "users",
                    ["user_id"],
                    ["id"],
                )

        inspector = inspect(bind)
        indexes = {
            index["name"]
            for index in inspector.get_indexes("conversations")
        }

        if "ix_conversations_user_id" not in indexes:
            op.create_index(
                "ix_conversations_user_id",
                "conversations",
                ["user_id"],
                unique=False,
            )


def downgrade():
    raise RuntimeError(
        "This migration is intentionally non-reversible to protect "
        "user accounts and existing conversation data."
    )
