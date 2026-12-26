"""Create core SHADOW tables for fresh databases.

Revision ID: 0003_create_core_tables
Revises: 0002_memory_ownership
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0003_create_core_tables"
down_revision = "0002_memory_ownership"
branch_labels = None
depends_on = None


def create_index_if_missing(
    table_name,
    index_name,
    columns,
):
    inspector = inspect(op.get_bind())

    if table_name not in inspector.get_table_names():
        return

    existing_indexes = {
        index["name"]
        for index in inspector.get_indexes(table_name)
    }

    if index_name not in existing_indexes:
        op.create_index(
            index_name,
            table_name,
            columns,
            unique=False,
        )


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    if "conversations" not in tables:
        op.create_table(
            "conversations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), nullable=True),
            sa.Column(
                "title",
                sa.String(length=200),
                nullable=False,
                server_default="New conversation",
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["user_id"],
                ["users.id"],
                name="fk_conversations_user_id_users",
            ),
        )

    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    if "messages" not in tables:
        op.create_table(
            "messages",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("conversation_id", sa.Integer(), nullable=False),
            sa.Column("role", sa.String(length=20), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["conversation_id"],
                ["conversations.id"],
                name="fk_messages_conversation_id_conversations",
                ondelete="CASCADE",
            ),
        )

    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    if "usage_records" not in tables:
        op.create_table(
            "usage_records",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("conversation_id", sa.Integer(), nullable=False),
            sa.Column("provider", sa.String(length=80), nullable=False),
            sa.Column("model_id", sa.String(length=255), nullable=False),
            sa.Column("prompt_tokens", sa.Integer(), nullable=True),
            sa.Column("completion_tokens", sa.Integer(), nullable=True),
            sa.Column("total_tokens", sa.Integer(), nullable=True),
            sa.Column("cost_usd", sa.Numeric(20, 12), nullable=True),
            sa.Column(
                "cost_status",
                sa.String(length=30),
                nullable=False,
                server_default="unavailable",
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["conversation_id"],
                ["conversations.id"],
                name="fk_usage_records_conversation_id_conversations",
                ondelete="CASCADE",
            ),
        )

    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    if "memories" not in tables:
        op.create_table(
            "memories",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), nullable=True),
            sa.Column(
                "category",
                sa.String(length=50),
                nullable=False,
                server_default="general",
            ),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column(
                "source",
                sa.String(length=50),
                nullable=False,
                server_default="conversation",
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["user_id"],
                ["users.id"],
                name="fk_memories_user_id_users",
            ),
        )

    # Create indexes only when they do not already exist.
    create_index_if_missing(
        "conversations",
        "ix_conversations_id",
        ["id"],
    )
    create_index_if_missing(
        "conversations",
        "ix_conversations_user_id",
        ["user_id"],
    )
    create_index_if_missing(
        "messages",
        "ix_messages_id",
        ["id"],
    )
    create_index_if_missing(
        "messages",
        "ix_messages_conversation_id",
        ["conversation_id"],
    )
    create_index_if_missing(
        "usage_records",
        "ix_usage_records_id",
        ["id"],
    )
    create_index_if_missing(
        "usage_records",
        "ix_usage_records_conversation_id",
        ["conversation_id"],
    )
    create_index_if_missing(
        "usage_records",
        "ix_usage_records_created_at",
        ["created_at"],
    )
    create_index_if_missing(
        "memories",
        "ix_memories_id",
        ["id"],
    )
    create_index_if_missing(
        "memories",
        "ix_memories_user_id",
        ["user_id"],
    )
    create_index_if_missing(
        "memories",
        "ix_memories_category",
        ["category"],
    )


def downgrade():
    raise RuntimeError(
        "This migration is intentionally non-reversible to protect "
        "SHADOW user data."
    )
