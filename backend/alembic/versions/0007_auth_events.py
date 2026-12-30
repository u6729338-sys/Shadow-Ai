
"""Create authentication audit events.

Revision ID: 0007_auth_events
Revises: 0006_refresh_sessions
"""

from alembic import op
import sqlalchemy as sa


revision = "0007_auth_events"
down_revision = "0006_refresh_sessions"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "auth_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "event_type",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
    )

    op.create_index(
        "ix_auth_events_user_id",
        "auth_events",
        ["user_id"],
    )

    op.create_index(
        "ix_auth_events_event_type",
        "auth_events",
        ["event_type"],
    )

    op.create_index(
        "ix_auth_events_created_at",
        "auth_events",
        ["created_at"],
    )


def downgrade():
    op.drop_index(
        "ix_auth_events_created_at",
        table_name="auth_events",
    )
    op.drop_index(
        "ix_auth_events_event_type",
        table_name="auth_events",
    )
    op.drop_index(
        "ix_auth_events_user_id",
        table_name="auth_events",
    )
    op.drop_table("auth_events")
